# -*- coding: utf-8 -*-
"""
Final Robust Scraper — coleta real via Playwright com interceptação de rede
- Betano + Bet365 (esqueleto funcional)
- Captura XHR/WebSocket, parsing genérico resiliente
- Suporte a mercados 1X2 (3-vias), DNB/AH0 e Moneyline (2-vias)
- Deduplicação por event_key + timestamp
- Integração com ArbitrageDetector/Database/RiskManager (interfaces esperadas)

ATENÇÃO LEGAL: automatizar navegação em sites de casas pode violar ToS. Use por sua conta e risco.
"""

import os
import re
import json
import time
import logging
from datetime import datetime
from typing import List, Dict, Optional, Any, Iterable, Tuple

from playwright.sync_api import sync_playwright, Page, BrowserContext

# ====== Config de Logging ======
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("final_robust_scraper.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

# ====== Dependências externas do projeto ======
try:
    from arbitrage_detector import ArbitrageDetector
    from database import DatabaseManager
    from risk_manager import RiskManager
except Exception:
    # Stubs opcionais para rodar sem os módulos do usuário (debug offline)
    class ArbitrageDetector:
        def find_arbitrage_opportunities(self, all_odds: List[Dict[str, Any]]):
            # Exemplo: detector real deve combinar odds entre casas diferentes por event_key
            # Aqui só retorna lista vazia como placeholder
            return []
        def validate_opportunity(self, opp: Dict[str, Any], balance: float) -> bool:
            return True
        def calculate_optimal_bet_sizes(self, opp: Dict[str, Any], balance: float) -> Dict[str, float]:
            return {"total_investment": 0.0, "guaranteed_profit": 0.0}
    class DatabaseManager:
        def get_current_balance(self) -> float: return 200.0
        def save_arbitrage_opportunity(self, opp: Dict[str, Any]) -> str: return "debug-id"
    class RiskManager:
        def __init__(self, db: DatabaseManager): pass
        def get_risk_metrics(self) -> Dict[str, Any]:
            return {"current_balance": 200.0, "consecutive_losses": 0, "monthly_profit": 0.0, "win_rate": 0.0}
        def should_stop_trading(self) -> Tuple[bool, str]: return (False, "")

# ====== Constantes ======
TIMEOUT_RESPONSE = 15000   # ms para esperar primeira resposta "de odds"
STREAM_EXTRA_MS  = 6000    # ms adicionais para drenar mais pacotes

SNAPSHOT_DIR = "snapshots"
os.makedirs(SNAPSHOT_DIR, exist_ok=True)

# Padrões de URLs onde normalmente chegam odds/mercados
ODDS_PATTERNS = [
    re.compile(r"danae[-]?webapi", re.I),
    re.compile(r"sportsbook", re.I),
    re.compile(r"api/.*(events|markets|odds|selections)", re.I),
    re.compile(r"bet365.*api", re.I),
    re.compile(r"(markets|odds|price|fixtures)", re.I),
]

def looks_like_odds(url: str) -> bool:
    return any(p.search(url) for p in ODDS_PATTERNS)

# Nomes canônicos de mercados
CANON_1X2_NAMES = {"1x2", "match result", "resultado da partida", "resultado final", "resultado", "full time result"}
CANON_DNB_NAMES = {"draw no bet", "empate anula", "dnb", "ah 0", "asian handicap 0"}
CANON_ML_NAMES  = {"match winner", "moneyline"}

HOME_KEYS = {"home", "casa", "mandante", "1", "h"}
DRAW_KEYS = {"draw", "empate", "x", "d"}
AWAY_KEYS = {"away", "fora", "visitante", "2", "a"}

# ====== Utilidades ======

def norm_text(s: str) -> str:
    s = (s or "").lower()
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    s = re.sub(r"\b(fc|sc|cf|ac|u19|u21|u23|ii|b)\b", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s

def event_key(home: str, away: str, league: str) -> str:
    return f"{norm_text(home)}|{norm_text(away)}|{norm_text(league)}"

# ====== Coletor base ======
class NetworkCollector:
    def __init__(self, context: BrowserContext, name: str, start_url: str, snapshot_file: str):
        self.context = context
        self.name = name
        self.start_url = start_url
        self.snapshot_path = os.path.join(SNAPSHOT_DIR, snapshot_file)

    def _safe_json(self, resp) -> Optional[Any]:
        try:
            if resp.status == 200:
                return resp.json()
        except Exception:
            return None
        return None

    def capture(self) -> List[Dict[str, Any]]:
        """Abre página, captura respostas de rede (XHR/WebSocket) por uma pequena janela.
        Retorna lista de blobs {url, data, ts}.
        """
        page: Page = self.context.new_page()
        captured: List[Dict[str, Any]] = []

        # Responses
        def on_response(resp):
            if resp.status == 200 and looks_like_odds(resp.url):
                data = self._safe_json(resp)
                if data is not None:
                    captured.append({"url": resp.url, "data": data, "ts": time.time()})
        page.on("response", on_response)

        # WebSockets
        def on_ws(ws):
            def on_frame(msg):
                try:
                    j = json.loads(msg)
                    captured.append({"url": "ws", "data": j, "ts": time.time()})
                except Exception:
                    pass
            ws.on("framereceived", on_frame)
        page.on("websocket", on_ws)

        logging.info(f"[{self.name}] Abrindo {self.start_url}")
        page.goto(self.start_url, wait_until="domcontentloaded")

        # Espera primeira resposta parecida com odds
        try:
            first = page.wait_for_response(lambda r: looks_like_odds(r.url) and r.status == 200, timeout=TIMEOUT_RESPONSE)
            _ = self._safe_json(first)
        except Exception:
            logging.warning(f"[{self.name}] Nenhuma resposta de odds no timeout inicial.")

        # Drenar mais pacotes
        page.wait_for_timeout(STREAM_EXTRA_MS)
        page.close()

        # Persistência NDJSON para debug
        try:
            with open(self.snapshot_path, "a", encoding="utf-8") as f:
                for blob in captured:
                    f.write(json.dumps(blob, ensure_ascii=False) + "\n")
        except Exception as e:
            logging.debug(f"[{self.name}] Falha ao gravar snapshot: {e}")

        logging.info(f"[{self.name}] Capturados {len(captured)} blobs de rede")
        return captured

    # ===== Parsing genérico =====
    def iter_dicts(self, obj: Any) -> Iterable[Dict[str, Any]]:
        if isinstance(obj, dict):
            yield obj
            for v in obj.values():
                yield from self.iter_dicts(v)
        elif isinstance(obj, list):
            for it in obj:
                yield from self.iter_dicts(it)

    def canon_market_type(self, name: str) -> Optional[str]:
        n = (name or "").strip().lower()
        if any(k in n for k in CANON_1X2_NAMES):
            return "1x2"
        if any(k in n for k in CANON_DNB_NAMES):
            return "dnb"
        if any(k in n for k in CANON_ML_NAMES):
            return "ml"
        return None

    def _odd_of(self, x: Dict[str, Any]) -> Optional[float]:
        # Ignore seleções suspensas
        st = (x.get("status") or "").lower()
        if st in {"suspended", "closed", "inactive"}:
            return None
        for k in ("odds", "price", "decimal", "oddsDecimal", "o"):
            v = x.get(k)
            if isinstance(v, (int, float)) and v > 1.01:
                return float(v)
        if isinstance(x.get("price"), dict):
            v = x["price"].get("decimal") or x["price"].get("d")
            if isinstance(v, (int, float)) and v > 1.01:
                return float(v)
        return None

    def extract_outcomes(self, market: Dict[str, Any]) -> Optional[Tuple[str, Dict[str, float]]]:
        name = (market.get("name") or market.get("marketName") or "").strip()
        mtype = self.canon_market_type(name)
        if not mtype:
            return None

        outs = market.get("outcomes") or market.get("selections") or []
        if not isinstance(outs, list) or len(outs) < 2:
            return None

        mapping: Dict[str, float] = {}
        for sel in outs:
            label = (sel.get("label") or sel.get("name") or sel.get("outcomeName") or sel.get("code") or "").strip().lower()
            val = self._odd_of(sel)
            if val is None:
                continue
            if label in HOME_KEYS:
                mapping["home"] = val
            elif label in DRAW_KEYS:
                mapping["draw"] = val
            elif label in AWAY_KEYS:
                mapping["away"] = val

        # Fallback por ordem (não ideal, mas melhor que nada)
        if not mapping:
            vals = [self._odd_of(x) for x in outs]
            vals = [v for v in vals if v]
            if len(vals) >= 2:
                mapping = {"home": vals[0], "away": vals[1]}
                if len(vals) >= 3:
                    mapping["draw"] = vals[1]  # heurística leve; revise se necessário

        # Validação mínima por tipo
        if mtype == "1x2" and not ({"home", "draw", "away"} <= mapping.keys()):
            return None
        if mtype in {"dnb", "ml"} and not ({"home", "away"} <= mapping.keys()):
            return None
        return (mtype, mapping)

    def parse_generic_events(self, blobs: List[Dict[str, Any]], source: str) -> List[Dict[str, Any]]:
        events: List[Dict[str, Any]] = []
        for blob in blobs:
            data = blob.get("data")
            ts = blob.get("ts", time.time())
            # Estrutura real da Betano (sem byId)
            events_data = (data or {}).get("events") or {}
            markets_data = (data or {}).get("markets") or {}
            sels_data = (data or {}).get("selections") or {}
            
            # Verificar se é estrutura byId ou direta
            if isinstance(events_data, dict) and "byId" in events_data:
                events_by_id = events_data["byId"]
                markets_by_id = markets_data.get("byId", {})
                sels_by_id = sels_data.get("byId", {})
            else:
                # Estrutura direta (Betano)
                events_by_id = events_data
                markets_by_id = markets_data
                sels_by_id = sels_data

            if events_by_id and markets_by_id:
                # Caminho indexado (mais rápido)
                for eid, ev in events_by_id.items():
                    # Suporte para diferentes estruturas de times
                    home_name = None
                    away_name = None
                    
                    # Estrutura da Betano (participants)
                    if "participants" in ev and isinstance(ev["participants"], list):
                        participants = ev["participants"]
                        for p in participants:
                            if p.get("isHome"):
                                home_name = p.get("name")
                            else:
                                away_name = p.get("name")
                    
                    # Estrutura padrão (homeTeam/awayTeam)
                    if not (home_name and away_name):
                        home = ev.get("homeTeam")
                        away = ev.get("awayTeam")
                        home_name = home.get("name") if isinstance(home, dict) else home
                        away_name = away.get("name") if isinstance(away, dict) else away
                    
                    if not (home_name and away_name):
                        continue
                        
                    league = ev.get("league") or ev.get("competition") or ev.get("zoneName") or ""
                    sport  = (ev.get("sport") or ev.get("sportName") or ev.get("sportId") or "").lower() or "futebol"
                    ek = event_key(home_name, away_name, league)

                    # Para cada mercado do evento
                    out_markets = []
                    market_ids = ev.get("markets", []) or ev.get("marketIdList", [])
                    for mid in market_ids:
                        m = markets_by_id.get(mid)
                        if not m:
                            continue
                        # hydrate selections ids -> dicts
                        if isinstance(m.get("selections"), list) and sels_by_id:
                            m = dict(m)  # copy
                            m["selections"] = [sels_by_id.get(sid, {}) for sid in m["selections"]]
                        parsed = self.extract_outcomes(m)
                        if parsed:
                            out_markets.append(parsed)

                    for mtype, mapping in out_markets:
                        events.append({
                            "source": source,
                            "event_key": ek,
                            "sport": sport or "futebol",
                            "league": league,
                            "market": mtype,
                            "outcomes": mapping,
                            "timestamp": int(ts),
                            "home_team": home_name,
                            "away_team": away_name,
                            "event_id": str(eid)
                        })
            else:
                # Caminho genérico: varrer dicts/listas
                # Descobrir candidatos a eventos + mercados na mesma resposta
                candidates = []
                for d in self.iter_dicts(data):
                    home = d.get("homeTeam") or d.get("home")
                    away = d.get("awayTeam") or d.get("away")
                    home_name = home.get("name") if isinstance(home, dict) else home
                    away_name = away.get("name") if isinstance(away, dict) else away
                    if not (home_name and away_name):
                        continue
                    league = d.get("league") or d.get("competition") or d.get("zoneName") or ""
                    sport  = (d.get("sport") or d.get("sportName") or "").lower() or "futebol"
                    ek = event_key(home_name, away_name, league)

                    # Se o próprio d parece um mercado
                    mtype = self.canon_market_type(d.get("name") or d.get("marketName") or "")
                    if mtype:
                        parsed = self.extract_outcomes(d)
                        if parsed:
                            candidates.append((ek, sport, league, parsed, home_name, away_name))

                for ek, sport, league, (mtype, mapping), home_name, away_name in candidates:
                    events.append({
                        "source": source,
                        "event_key": ek,
                        "sport": sport or "futebol",
                        "league": league,
                        "market": mtype,
                        "outcomes": mapping,
                        "timestamp": int(ts),
                        "home_team": home_name,
                        "away_team": away_name,
                        "event_id": ""
                    })
        return events

    @staticmethod
    def dedup_latest(events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Mantém o último registro por (source, event_key, market)."""
        best: Dict[Tuple[str, str, str], Dict[str, Any]] = {}
        for e in events:
            key = (e.get("source",""), e.get("event_key",""), e.get("market",""))
            cur = best.get(key)
            if (cur is None) or (e.get("timestamp",0) >= cur.get("timestamp",0)):
                best[key] = e
        return list(best.values())

# ====== Coletores específicos ======
class BetanoCollector(NetworkCollector):
    def __init__(self, context: BrowserContext):
        super().__init__(context, name="Betano", start_url="https://www.betano.bet.br/live", snapshot_file="betano.ndjson")
    def collect(self) -> List[Dict[str, Any]]:
        blobs = self.capture()
        events = self.parse_generic_events(blobs, source="betano")
        return self.dedup_latest(events)

class Bet365Collector(NetworkCollector):
    def __init__(self, context: BrowserContext):
        super().__init__(context, name="Bet365", start_url="https://www.bet365.bet.br/#/IP/", snapshot_file="bet365.ndjson")
    def collect(self) -> List[Dict[str, Any]]:
        blobs = self.capture()
        events = self.parse_generic_events(blobs, source="bet365")
        return self.dedup_latest(events)

# ====== Orquestrador principal ======
class FinalRobustScraper:
    def __init__(self):
        self.playwright = None
        self.ctx_betano: Optional[BrowserContext] = None
        self.ctx_365: Optional[BrowserContext] = None

        self.db = DatabaseManager()
        self.risk = RiskManager(self.db)
        self.detector = ArbitrageDetector()

        self.total_scans = 0
        self.total_opps = 0
        self.total_viable = 0
        self.start_time = datetime.now()

        self.betano_events: List[Dict[str, Any]] = []
        self.bet365_events: List[Dict[str, Any]] = []

    def setup_browsers(self):
        logging.info("Inicializando Playwright e contextos persistentes...")
        self.playwright = sync_playwright().start()
        self.ctx_betano = self.playwright.chromium.launch_persistent_context(
            user_data_dir="profiles/betano", headless=False, channel="chrome"
        )
        self.ctx_365 = self.playwright.chromium.launch_persistent_context(
            user_data_dir="profiles/bet365", headless=False, channel="chrome"
        )
        logging.info("Contextos prontos. Faça login manual se necessário (uma vez).")

    def collect_all(self):
        logging.info("Coletando dados (Betano + Bet365)...")
        self.betano_events = BetanoCollector(self.ctx_betano).collect()
        logging.info(f"Betano: {len(self.betano_events)} eventos")
        self.bet365_events = Bet365Collector(self.ctx_365).collect()
        logging.info(f"Bet365: {len(self.bet365_events)} eventos")

    def _to_detector_rows(self, events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Transforma eventos (multi-mercado) em linhas simples para o detector.
        Uma linha por mercado por casa.
        """
        rows: List[Dict[str, Any]] = []
        for e in events:
            m = e.get("market")
            out = e.get("outcomes", {})
            row = {
                "house": e.get("source"),
                "sport": e.get("sport", "futebol"),
                "market": m,
                "home_team": e.get("home_team"),
                "away_team": e.get("away_team"),
                "event_key": e.get("event_key"),
                "timestamp": e.get("timestamp", int(time.time())),
                "home_odds": out.get("home"),
                "draw_odds": out.get("draw", 0.0),
                "away_odds": out.get("away"),
            }
            # Validação mínima
            if m == "1x2" and (not (row["home_odds"] and row["draw_odds"] and row["away_odds"])):
                continue
            if m in {"dnb", "ml"} and (not (row["home_odds"] and row["away_odds"])):
                continue
            rows.append(row)
        return rows

    def scan_once(self):
        self.total_scans += 1
        logging.info(f"\n=== VARREDURA #{self.total_scans} ===")
        self.collect_all()

        if not (self.betano_events or self.bet365_events):
            logging.warning("Nada coletado de nenhuma casa.")
            return

        all_rows = self._to_detector_rows(self.betano_events) + self._to_detector_rows(self.bet365_events)
        logging.info(f"Linhas para detector: {len(all_rows)}")

        # Detector deve combinar por event_key entre casas diferentes
        opportunities = self.detector.find_arbitrage_opportunities(all_rows)
        if not opportunities:
            logging.info("Nenhuma oportunidade no momento.")
            return

        self.total_opps += len(opportunities)
        logging.info(f"Encontradas {len(opportunities)} oportunidades.")

        bal = self.db.get_current_balance()
        viable = 0
        for opp in opportunities:
            if self.detector.validate_opportunity(opp, bal):
                viable += 1
                self.total_viable += 1
                adj = self.detector.calculate_optimal_bet_sizes(opp, bal)
                logging.info(
                    f"OPP VIÁVEL | {opp.get('event_name','?')} | lucro {opp.get('profit_percentage',0):.2f}% | "
                    f"invest R$ {adj.get('total_investment',0):.2f} | garantido R$ {adj.get('guaranteed_profit',0):.2f}"
                )
                oid = self.db.save_arbitrage_opportunity(opp)
                logging.info(f"Salvo ID: {oid}")

        if viable == 0:
            logging.info("Nenhuma oportunidade viável para o saldo atual.")

    def show_stats(self):
        rt = (datetime.now() - self.start_time).total_seconds() / 3600
        met = self.risk.get_risk_metrics()
        logging.info("\n=== ESTATÍSTICAS ===")
        logging.info(f"Tempo: {rt:.1f} h | Varreduras: {self.total_scans}")
        logging.info(f"Oportunidades: {self.total_opps} | Viáveis: {self.total_viable}")
        logging.info(
            f"Saldo: R$ {met.get('current_balance',0):.2f} | Perdas cons.: {met.get('consecutive_losses',0)} | "
            f"Lucro mensal: R$ {met.get('monthly_profit',0):.2f} | Win rate: {met.get('win_rate',0):.1f}%"
        )

    def close(self):
        if self.ctx_betano:
            self.ctx_betano.close()
        if self.ctx_365:
            self.ctx_365.close()
        if self.playwright:
            self.playwright.stop()

# ====== CLI simples ======
def main():
    import argparse
    ap = argparse.ArgumentParser(description="Final Robust Scraper")
    ap.add_argument("action", choices=["scan", "stats"], help="scan=uma varredura | stats=mostrar estatísticas")
    args = ap.parse_args()

    bot = FinalRobustScraper()
    try:
        bot.setup_browsers()
        if args.action == "scan":
            bot.scan_once()
            bot.show_stats()
        else:
            bot.show_stats()
    except KeyboardInterrupt:
        logging.info("Interrompido pelo usuário.")
    finally:
        bot.close()

if __name__ == "__main__":
    main()