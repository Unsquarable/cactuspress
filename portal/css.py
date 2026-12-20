"""Books-Cactus & Cactus Fair stylesheet builder (`portal/css.py`).

Extracted from `scripts/build_site.py` to keep portal CSS cleanly separated
from HTML assembly and build orchestration.
"""

from __future__ import annotations

from generators.horticulturalists import HORTICULTURALISTS_CSS


def build_css(tokens: dict) -> str:
    c = tokens["colors"]
    t = tokens["typography"]
    return f""":root {{
  --cream: {c['newsprintCream']};
  --ink: {c['inkBlack']};
  --sage: {c['pricklySage']};
  --crimson: {c['bloodCrimson']};
  --bandaid: {c['bandAidTan']};
  --ochre: {c['desertOchre']};
  --shadow: {c['paperShadow']};
  --font-display: {t['display']};
  --font-body: {t['body']};
  --font-mono: {t['mono']};
}}
* {{ box-sizing: border-box; }}
body {{
  margin: 0;
  background: var(--cream);
  color: var(--ink);
  font-family: var(--font-body);
  line-height: 1.65;
}}
a {{ color: var(--crimson); text-decoration-thickness: 1.5px; }}
a:hover {{ background: var(--bandaid); color: var(--ink); }}
header.site-header {{
  border-bottom: 3px solid var(--ink);
  padding: 1.2rem 1.5rem;
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
  background: var(--cream);
}}
.brand {{
  font-family: var(--font-mono);
  font-weight: 700;
  letter-spacing: 0.16em;
  font-size: 1.15rem;
  color: var(--sage);
  text-decoration: none;
}}
nav a {{
  font-family: var(--font-mono);
  font-size: 0.85rem;
  margin-left: 1rem;
  color: var(--ink);
  text-decoration: none;
  border-bottom: 2px solid transparent;
}}
nav a:hover {{ border-bottom-color: var(--crimson); background: none; }}
main {{ max-width: 960px; margin: 0 auto; padding: 2rem 1.5rem 4rem; }}
h1, h2, h3 {{ font-family: var(--font-display); line-height: 1.2; }}
code, .mono {{ font-family: var(--font-mono); font-size: 0.88em; }}
.card {{
  border: 2.5px solid var(--ink);
  background: var(--cream);
  padding: 1.25rem;
  margin-bottom: 1.5rem;
  box-shadow: 5px 5px 0 var(--ink);
}}
.stamp {{
  display: inline-block;
  font-family: var(--font-mono);
  font-size: 0.76rem;
  font-weight: 700;
  padding: 0.25rem 0.6rem;
  border: 2px dashed var(--crimson);
  color: var(--crimson);
  transform: rotate(-1.5deg);
}}
.pill {{
  display: inline-block;
  font-family: var(--font-mono);
  font-size: 0.78rem;
  padding: 0.22rem 0.65rem;
  border-radius: 999px;
  background: var(--ink);
  color: var(--cream);
  margin: 0.15rem 0.35rem 0.15rem 0;
}}
.pill.sage {{ background: var(--sage); }}
.pill.crimson {{ background: var(--crimson); }}
.grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 1.5rem; }}

/* ==========================================================================
   100dvh Crisp Sunny Sky Market Landing Page (Zero Vertical Scroll)
   ========================================================================== */
html:has(body.market-page), body.market-page {{
  height: 100dvh;
  max-height: 100dvh;
  overflow: hidden;
  margin: 0;
  padding: 0;
}}
body.market-page {{
  background: linear-gradient(180deg, #4FB3F6 0%, #8FD3FB 50%, #D4EFFE 88%, #EAF7FF 100%);
  display: flex;
  flex-direction: column;
  position: relative;
}}
body.market-page main {{
  flex: 1 1 auto;
  min-height: 0;
  width: 100%;
  max-width: min(95vw, 1760px);
  margin: 0 auto;
  padding: 0 1.25rem;
  display: flex;
  flex-direction: column;
  position: relative;
  z-index: 2;
}}
body.market-page footer.site-footer {{
  display: none;
}}

/* Sun positioned clearly below the striped awning in the open sky behind the stall */
.sky-sun {{
  position: fixed;
  top: 66px;
  right: 8%;
  width: 156px;
  height: 156px;
  pointer-events: none;
  z-index: 1;
  transition: right 0.6s cubic-bezier(0.22, 1, 0.36, 1), top 0.6s ease;
}}
@keyframes sunSpin {{
  from {{ transform: rotate(0deg); }}
  to {{ transform: rotate(360deg); }}
}}
.sky-sun .sun-rays {{
  transform-origin: 90px 90px;
  animation: sunSpin 52s linear infinite;
}}
.market-landscape {{
  position: fixed;
  left: 0;
  right: 0;
  bottom: 118px;
  width: 100%;
  height: 56vh;
  pointer-events: none;
  z-index: 0;
}}
.landscape-scene {{
  opacity: 0;
  transition: opacity 0.45s ease;
}}
.landscape-scene.active {{
  opacity: 1;
}}

/* Tiny Far-Away Horizon Cameos (Dolphin, Seagull, Godzilla, Balloon) */
.horizon-cameo {{
  opacity: 0;
  pointer-events: none;
}}
@keyframes cameoDolphin {{
  0% {{ opacity: 0; transform: translate(0, 32px) rotate(-25deg); }}
  25% {{ opacity: 1; }}
  50% {{ opacity: 1; transform: translate(44px, -24px) rotate(8deg); }}
  80% {{ opacity: 1; }}
  100% {{ opacity: 0; transform: translate(88px, 34px) rotate(32deg); }}
}}
@keyframes cameoSeagull {{
  0% {{ opacity: 0; transform: translate(-70px, 6px); }}
  15%, 85% {{ opacity: 0.95; }}
  50% {{ transform: translate(55px, -16px); }}
  100% {{ opacity: 0; transform: translate(185px, 4px); }}
}}
@keyframes cameoGodzilla {{
  0% {{ opacity: 0; transform: translateY(42px); }}
  22% {{ opacity: 0.92; transform: translateY(0px); }}
  72% {{ opacity: 0.92; transform: translateY(-3px); }}
  100% {{ opacity: 0; transform: translateY(44px); }}
}}
@keyframes cameoBalloon {{
  0% {{ opacity: 0; transform: translate(-40px, 18px); }}
  20%, 80% {{ opacity: 0.92; }}
  100% {{ opacity: 0; transform: translate(110px, -28px); }}
}}
@keyframes cameoNess {{
  0% {{ opacity: 0; transform: translate(-25px, 28px); }}
  22% {{ opacity: 0.95; transform: translate(0, 0); }}
  75% {{ opacity: 0.95; transform: translate(42px, 2px); }}
  100% {{ opacity: 0; transform: translate(64px, 30px); }}
}}
@keyframes cameoUfo {{
  0% {{ opacity: 0; transform: translate(-90px, -10px) rotate(-6deg); }}
  20% {{ opacity: 0.96; transform: translate(0, 0) rotate(0deg); }}
  70% {{ opacity: 0.96; transform: translate(24px, -6px) rotate(4deg); }}
  100% {{ opacity: 0; transform: translate(130px, -22px) rotate(-8deg); }}
}}
@keyframes cameoRise {{
  0% {{ opacity: 0; transform: translateY(46px); }}
  24% {{ opacity: 0.95; transform: translateY(0); }}
  76% {{ opacity: 0.95; transform: translateY(-4px); }}
  100% {{ opacity: 0; transform: translateY(48px); }}
}}
.horizon-cameo.play-dolphin {{ animation: cameoDolphin 2.6s ease-in-out forwards; }}
.horizon-cameo.play-seagull {{ animation: cameoSeagull 4.8s ease-in-out forwards; }}
.horizon-cameo.play-godzilla {{ animation: cameoGodzilla 4.2s ease-in-out forwards; }}
.horizon-cameo.play-balloon {{ animation: cameoBalloon 5.2s ease-in-out forwards; }}
.horizon-cameo.play-ness {{ animation: cameoNess 4.6s ease-in-out forwards; }}
.horizon-cameo.play-periscope {{ animation: cameoRise 3.8s ease-in-out forwards; }}
.horizon-cameo.play-ufo {{ animation: cameoUfo 4.8s ease-in-out forwards; }}
.horizon-cameo.play-kraken {{ animation: cameoRise 4.4s ease-in-out forwards; }}
.horizon-cameo.play-cthulhu {{ animation: cameoRise 5.0s ease-in-out forwards; }}
.horizon-cameo {{
  pointer-events: auto;
  cursor: pointer;
}}

/* Top-of-Website Striped Stall Cover with "CACTUS PRESS" embedded */
.stall-cover-top {{
  flex: 0 0 auto;
  position: relative;
  z-index: 5;
  margin: 14px 0 0;
  border: 3.5px solid var(--ink);
  border-radius: 10px 10px 0 0;
  background: repeating-linear-gradient(
    90deg,
    var(--stall-accent, #2D6A4F) 0 38px,
    #FFFFFF 38px 76px
  );
  box-shadow: 0 6px 0 var(--ink);
  padding: 0.65rem 1.25rem;
  display: flex;
  justify-content: center;
  align-items: center;
}}
.stall-cover-plaque {{
  background: #FFFFFF;
  border: 3px solid var(--ink);
  box-shadow: 4px 4px 0 var(--ink);
  padding: 0.3rem 1.35rem;
  text-align: center;
  display: inline-flex;
  flex-direction: column;
  align-items: center;
}}
.shop-name-link {{
  font-family: var(--font-display);
  font-size: 1.7rem;
  font-weight: 700;
  color: var(--ink);
  text-decoration: none;
  letter-spacing: 0.08em;
  line-height: 1.05;
}}
.shop-name-link:hover {{ color: var(--stall-accent, var(--sage)); background: none; }}
.stall-cover-sub {{
  font-family: var(--font-mono);
  font-size: 0.72rem;
  font-weight: 700;
  color: var(--stall-accent, var(--sage));
  margin-top: 0.1rem;
}}
.stall-cover-sub a {{ color: inherit; text-decoration: none; }}
.stall-cover-sub a:hover {{ text-decoration: underline; background: none; }}

/* Open-Back Market Stall with Real Wooden Pillars & Market Table */
.stall-stage {{
  flex: 1 1 auto;
  min-height: 0;
  display: flex;
  flex-direction: column;
  position: relative;
  z-index: 2;
  pointer-events: none;
}}
.stall-panel {{
  display: none;
  flex: 1 1 auto;
  min-height: 0;
  flex-direction: column;
  position: relative;
  pointer-events: none;
}}
.stall-panel.active {{
  display: flex;
}}
.stall-open-frame {{
  flex: 1 1 auto;
  min-height: 0;
  margin: 0 18px;
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
  position: relative;
  background: transparent;
  padding: 0 18px;
  pointer-events: none;
}}
/* Left & Right Timber Stall Pillars supporting the awning */
.stall-open-frame::before,
.stall-open-frame::after {{
  content: "";
  position: absolute;
  top: 0;
  bottom: 0;
  width: 18px;
  background: repeating-linear-gradient(
    180deg,
    #B07D56 0 26px,
    #9C6B46 26px 52px
  );
  border-left: 3px solid var(--ink);
  border-right: 3px solid var(--ink);
  z-index: 1;
}}
.stall-open-frame::before {{ left: 0; }}
.stall-open-frame::after {{ right: 0; }}

/* Trail of Cuttings dossier cards (Specimen Sheet & Reading Room) */
.vine-trail-list {{
  display: flex;
  flex-direction: column;
  gap: 0.65rem;
  margin-top: 0.55rem;
}}
.vine-cutting-card {{
  display: grid;
  grid-template-columns: 108px minmax(0, 1fr);
  gap: 0.78rem;
  align-items: start;
  border: 2px solid var(--ink);
  border-left: 5px solid #2D6A4F;
  background: #FAF8F2;
  padding: 0.65rem 0.78rem;
  font-size: 0.84rem;
  line-height: 1.44;
}}
.vine-cutting-card svg {{
  width: 106px;
  height: 106px;
  display: block;
  border: 1.8px solid var(--ink);
  background: #FFFDF7;
}}
@media (max-width: 560px) {{
  .vine-cutting-card {{ grid-template-columns: 1fr; }}
  .vine-cutting-card svg {{ width: 120px; height: 120px; }}
}}
.vine-cutting-head {{
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem;
  align-items: center;
  font-family: var(--font-mono);
  font-size: 0.68rem;
  margin-bottom: 0.28rem;
}}
.vine-cutting-pill {{
  background: #D8F3DC;
  color: #161614;
  border: 1px solid #161614;
  padding: 0.04rem 0.32rem;
  font-weight: 700;
  text-transform: uppercase;
}}
.vine-cutting-pruned {{
  margin: 0.35rem 0 0;
  padding-top: 0.32rem;
  border-top: 1px dashed rgba(22,22,20,0.3);
  font-size: 0.8rem;
  color: #3D3A34;
}}
/* Gazette Page 2: Single-column flow with wide side-by-side species explainer cards */
.newspaper-page-species {{
  column-count: 1 !important;
}}
.species-compare-stack {{
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  margin: 0.45rem 0 0.9rem;
}}
.species-explainer-card {{
  display: grid;
  grid-template-columns: minmax(0, 1fr) 236px;
  gap: 0.95rem;
  align-items: center;
  border: 2.2px solid #161614;
  background: #FFFDF7;
  padding: 0.72rem 0.9rem;
  box-shadow: 4px 4px 0 #161614;
  font-size: 0.82rem;
  line-height: 1.48;
}}
.species-explainer-card h4 {{
  margin: 0 0 0.32rem;
  font-family: var(--font-mono);
  font-size: 0.82rem;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: #1B4332;
}}
.species-explainer-card ul {{
  margin: 0.3rem 0 0;
  padding-left: 1.1rem;
}}
.species-explainer-card li {{
  margin-bottom: 0.22rem;
}}
.species-explainer-fig {{
  margin: 0;
  text-align: center;
  background: #FAF6EC;
  border: 1.8px solid #161614;
  padding: 0.45rem 0.4rem;
}}
.species-explainer-fig figcaption {{
  font-family: var(--font-mono);
  font-size: 0.64rem;
  color: #3D3A34;
  margin-top: 0.28rem;
  line-height: 1.3;
}}
.cultivar-dual-grid {{
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 0.75rem;
  margin: 0.75rem 0;
}}
.lab-chooser-stage {{
  min-height: min(62vh, 520px);
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 0.4rem 0 1.4rem;
}}
.lab-species-picker {{
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 1rem;
  margin: 0.9rem 0 0.6rem;
}}
.lab-species-btn {{
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: 0.55rem;
  background: #FFFDF7;
  color: var(--ink);
  border: 3px solid var(--ink);
  box-shadow: 5px 5px 0 var(--ink);
  padding: 1.15rem 1rem 1rem;
  cursor: pointer;
  transition: transform 0.14s ease, background 0.14s ease, box-shadow 0.14s ease;
}}
.lab-species-btn:hover {{
  transform: translateY(-3px);
  background: #FFF9E2;
  box-shadow: 7px 7px 0 var(--ink);
}}
.lab-species-btn.active {{
  background: #D8F3DC;
  border-color: #1B4332;
  box-shadow: 6px 6px 0 #1B4332;
}}
.lab-species-thumb {{
  width: 152px;
  height: 140px;
  background: #FAF6EC;
  border: 2.5px solid var(--ink);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 0.2rem;
}}
.lab-species-btn-title {{
  font-family: var(--font-mono);
  font-size: 0.92rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  display: block;
}}
.lab-species-btn-sub {{
  font-size: 0.82rem;
  line-height: 1.45;
  color: #3D3A34;
  display: block;
  max-width: 34ch;
}}
.lab-species-cta {{
  margin-top: auto;
  padding: 0.36rem 0.78rem;
  background: #161614;
  color: #FAF9F5;
  font-family: var(--font-mono);
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.04em;
}}
.lab-species-btn.active .lab-species-cta {{
  background: #1B4332;
}}
@media (max-width: 680px) {{
  .species-explainer-card {{ grid-template-columns: 1fr; }}
  .cultivar-dual-grid {{ grid-template-columns: 1fr; }}
  .lab-species-picker {{ grid-template-columns: 1fr; }}
}}

/* Connected Stepped Back Riser Shelf (Perspective 2-Row Display on the Market Table) */
.upper-shelf-wrap {{
  display: none;
  flex-direction: column;
  position: relative;
  z-index: 2;
  margin: 0 4px -214px;
  overflow: hidden;
}}
.stall-panel.two-tier .upper-shelf-wrap {{
  display: flex;
}}
.upper-shelf-wrap .table-scroll {{
  padding: 0 38px;
  gap: 1.5rem;
  overflow-x: auto;
  overflow-y: hidden;
  pointer-events: auto;
  scroll-snap-type: x mandatory;
  scrollbar-width: none;
}}
.upper-shelf-wrap .table-scroll::-webkit-scrollbar {{ display: none; }}
.stall-panel.two-tier.even-split .upper-shelf-wrap .table-scroll {{
  padding: 0 38px;
}}
.upper-shelf-wrap .shop-specimen {{
  flex: 0 0 144px;
  filter: brightness(0.96);
  transition: transform 0.16s ease, filter 0.16s ease;
}}
.upper-shelf-wrap .shop-specimen:hover {{
  filter: brightness(1);
  z-index: 8;
}}
.upper-shelf-wrap .shop-specimen .cactus-hit {{
  width: 132px;
  height: 122px;
}}
.upper-shelf-wrap .plant-label {{
  width: 138px;
  height: 44px;
  margin-top: -10px;
  margin-bottom: 8px;
  padding: 0.35rem 0.45rem;
}}
.upper-shelf-wrap .plant-label .label-title {{
  font-size: calc(var(--tag-size, 0.9rem) * 0.8);
  -webkit-line-clamp: 2;
}}
.upper-shelf-props {{
  display: none;
  align-items: flex-end;
  justify-content: center;
  gap: 1.4rem;
  padding: 0.2rem 1rem 0;
  position: relative;
  z-index: 3;
}}
.upper-shelf-props .tip-jar-link,
.upper-shelf-props .table-cultivars-book {{
  position: static;
  left: auto;
  bottom: auto;
  transform: none;
}}
.upper-shelf-ledge {{
  height: 14px;
  margin: 0 30px;
  background: #F4F1E8;
  border: 3px solid var(--ink);
  border-radius: 3px;
  box-shadow: 0 4px 0 rgba(22, 22, 20, 0.18);
  position: relative;
  z-index: 2;
}}
.upper-shelf-riser {{
  height: 174px;
  margin: 0 42px;
  background: repeating-linear-gradient(
    90deg,
    #C69363 0 64px,
    #BC8858 64px 128px
  );
  border-left: 3px solid var(--ink);
  border-right: 3px solid var(--ink);
  box-shadow: inset 0 8px 0 rgba(22, 22, 20, 0.16);
}}
.stall-panel.two-tier .table-browse-wrap {{
  z-index: 4;
  pointer-events: none;
}}
.stall-panel.two-tier .table-browse-wrap .table-scroll {{
  padding: 0.4rem 38px 0 38px;
  gap: 1.5rem;
  pointer-events: auto;
}}
.stall-panel.two-tier .table-browse-wrap .shop-specimen,
.stall-panel.two-tier .table-browse-wrap .table-arrow {{
  pointer-events: auto;
}}
.stall-panel.two-tier .table-browse-wrap .shop-specimen {{
  flex: 0 0 182px;
}}
.stall-panel.two-tier .table-browse-wrap .shop-specimen .cactus-hit {{
  width: 168px;
  height: 156px;
}}
.stall-panel.two-tier .table-browse-wrap .plant-label {{
  width: 174px;
  height: 52px;
  margin-top: -14px;
  padding: 0.4rem 0.55rem;
}}
.stall-panel.two-tier .table-browse-wrap .plant-label .label-title {{
  -webkit-line-clamp: 2;
}}
.stall-panel.two-tier .table-legs {{
  height: 52px;
}}

/* Horizontal Table Browse Track with Left/Right Scroll Arrows (Strictly Inset Inside Poles) */
.table-browse-wrap {{
  position: relative;
  z-index: 4;
  margin: 0 4px;
  display: flex;
  align-items: flex-end;
  overflow: hidden;
  pointer-events: none;
}}
.table-scroll {{
  flex: 1 1 auto;
  display: flex;
  flex-wrap: nowrap;
  align-items: flex-end;
  justify-content: space-evenly;
  gap: 1.35rem;
  overflow-x: auto;
  overflow-y: hidden;
  padding: 0.4rem 38px 0 38px;
  scroll-behavior: smooth;
  scroll-snap-type: x mandatory;
  scrollbar-width: none;
  pointer-events: auto;
}}
.table-scroll::-webkit-scrollbar {{ display: none; }}
.table-scroll .shop-specimen {{
  scroll-snap-align: start;
}}
.table-scroll .shop-specimen,
.table-browse-wrap .table-arrow {{
  pointer-events: auto;
}}
.table-scroll.is-overflowing {{
  justify-content: flex-start;
}}
.table-arrow {{
  position: absolute;
  top: 44%;
  transform: translateY(-50%);
  z-index: 7;
  padding: 0.42rem 0.78rem;
  border-radius: 999px;
  border: 2.5px solid var(--ink);
  background: #FFF3B0;
  color: var(--ink);
  font-family: var(--font-mono);
  font-size: 0.74rem;
  font-weight: 700;
  line-height: 1;
  cursor: pointer;
  box-shadow: 3px 3px 0 var(--ink);
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
  white-space: nowrap;
}}
.table-arrow:hover {{ background: #FFFFFF; }}
.table-arrow.prev {{ left: 10px; animation: hintLeft 1.8s ease-in-out infinite; }}
.table-arrow.next {{ right: 10px; animation: hintRight 1.8s ease-in-out infinite; }}
.table-arrow.hidden {{ display: none; }}

/* Lower-Left Floor Dock for Tip Jar & Cultivars Memorial Book (mirrors .basket-dock on lower-right) */
.left-props-dock {{
  position: fixed;
  bottom: 52px;
  left: 24px;
  z-index: 35;
  display: flex;
  align-items: flex-end;
  gap: 10px;
  pointer-events: auto;
}}
.left-props-dock .tip-jar-link,
.left-props-dock .table-cultivars-book {{
  position: static;
  left: auto;
  bottom: auto;
}}
.left-props-dock .tip-jar-link svg {{
  width: 58px;
  height: auto;
}}
.left-props-dock .table-cultivars-book svg {{
  width: 82px;
  height: auto;
}}
@media (max-width: 768px) {{
  .left-props-dock {{ display: none !important; }}
}}
/* Illustrated Glass Tip Jar */
.tip-jar-link {{
  position: absolute;
  left: 14px;
  bottom: calc(100% - 4px);
  z-index: 6;
  display: inline-flex;
  flex-direction: column;
  align-items: center;
  text-decoration: none;
  color: var(--ink);
  transition: transform 0.18s ease;
}}
.tip-jar-link:hover {{
  transform: rotate(-5deg) translateY(-4px);
  background: none;
}}
.tip-jar-link svg {{
  filter: drop-shadow(3px 3px 0 rgba(22, 22, 20, 0.2));
}}
/* Compact Cultivars Memorial Book-Catalogue resting flush on the left tabletop beside the Tip Jar */
.table-cultivars-book {{
  position: absolute;
  left: 84px;
  bottom: calc(100% - 6px);
  z-index: 6;
  background: transparent;
  border: none;
  padding: 0;
  cursor: pointer;
  display: inline-flex;
  flex-direction: column;
  align-items: center;
  transition: transform 0.18s ease, filter 0.18s ease;
}}
.table-cultivars-book:hover,
.table-cultivars-book:focus-visible {{
  transform: translateY(-4px) rotate(-2deg);
  filter: drop-shadow(0 0 10px rgba(255, 224, 102, 0.9));
  outline: none;
}}
.table-cultivars-book.empty {{
  cursor: pointer;
}}
.table-cultivars-book.empty:hover {{
  transform: translateY(-4px) rotate(-2deg);
  filter: drop-shadow(0 0 10px rgba(255, 224, 102, 0.9));
}}
@keyframes hintLeft {{
  0%, 100% {{ transform: translateY(-50%) translateX(0); }}
  50% {{ transform: translateY(-50%) translateX(-4px); }}
}}
@keyframes hintRight {{
  0%, 100% {{ transform: translateY(-50%) translateX(0); }}
  50% {{ transform: translateY(-50%) translateX(4px); }}
}}

/* Realistic Illustrated Market Table (White Top + Wooden Apron + Legs) */
.market-table-body {{
  flex: 0 0 auto;
  position: relative;
  z-index: 3;
  pointer-events: auto;
}}
.table-surface {{
  height: 22px;
  margin: 0 -6px;
  background: #FFFFFF;
  border: 3.5px solid var(--ink);
  border-radius: 4px;
  box-shadow: 0 5px 0 rgba(22, 22, 20, 0.2);
}}
.table-apron {{
  height: 30px;
  margin: 0 10px;
  background: #D4A373;
  border-left: 3px solid var(--ink);
  border-right: 3px solid var(--ink);
  border-bottom: 3px solid var(--ink);
  box-shadow: inset 0 5px 0 rgba(22, 22, 20, 0.14);
}}
.table-legs {{
  height: 76px;
  margin: 0 26px;
  display: flex;
  justify-content: space-between;
  position: relative;
}}
.table-legs::before,
.table-legs::after {{
  content: "";
  width: 22px;
  height: 100%;
  background: #B07D56;
  border-left: 3px solid var(--ink);
  border-right: 3px solid var(--ink);
  box-shadow: inset -4px 0 0 rgba(22, 22, 20, 0.14);
}}

/* Regular Potted Cactus Standing Flush on the White Table */
.shop-specimen {{
  flex: 0 0 215px;
  display: flex;
  flex-direction: column;
  align-items: center;
  position: relative;
  cursor: grab;
  user-select: none;
  padding-bottom: 0;
  transition: transform 0.16s ease;
}}
.shop-specimen:active {{ cursor: grabbing; }}
.shop-specimen.dragging {{ opacity: 0.45; transform: scale(0.94); }}
.shop-specimen.domesticated .cactus-hit {{
  width: 184px;
  height: 200px;
}}
.shop-specimen.domesticated .cactus-hit:hover,
.shop-specimen.domesticated .cactus-hit:focus-visible {{
  transform: translateY(-4px) rotate(1.5deg);
  filter: drop-shadow(0 0 10px rgba(255, 224, 102, 0.85));
}}
/* Memorial Book-Catalogue of Lost Species (Always-Present Sold Out Display) */
.memorial-catalogue-item {{
  flex: 0 0 240px;
  display: flex;
  flex-direction: column;
  align-items: center;
  position: relative;
  user-select: none;
  pointer-events: auto;
}}
.memorial-book-hit {{
  background: transparent;
  border: none;
  padding: 0;
  cursor: pointer;
  display: block;
  transition: transform 0.18s ease, filter 0.18s ease;
}}
.memorial-book-hit:hover,
.memorial-book-hit:focus-visible {{
  transform: translateY(-5px) rotate(-1deg);
  filter: drop-shadow(0 0 12px rgba(255, 224, 102, 0.85));
  outline: none;
}}
.memorial-catalogue-item.empty .memorial-book-hit {{
  cursor: default;
  filter: grayscale(0.45) opacity(0.82);
}}
.memorial-catalogue-item.empty .memorial-book-hit:hover {{
  transform: none;
  filter: grayscale(0.45) opacity(0.82);
}}
.memorial-catalogue-item.empty .plant-label {{
  cursor: default;
  background: #EFECE4;
  color: #5C5B55;
}}
.memorial-album-card {{
  position: relative;
  width: min(1120px, 96vw);
  max-height: 94dvh;
  overflow-y: auto;
  background: #2C2A35;
  color: #F4F1E8;
  border: 4px solid var(--ink);
  box-shadow: 10px 10px 0 var(--ink);
  padding: 1.4rem 1.5rem 1.5rem;
}}
.memorial-album-header {{
  text-align: center;
  border-bottom: 2px dashed rgba(244, 241, 232, 0.35);
  padding-bottom: 0.8rem;
  margin-bottom: 1.1rem;
}}
.memorial-album-header h2 {{
  margin: 0;
  font-family: var(--font-display);
  font-size: 1.45rem;
  letter-spacing: 0.04em;
  color: #F4D35E;
}}
.memorial-album-header p {{
  margin: 0.3rem 0 0;
  font-family: var(--font-mono);
  font-size: 0.74rem;
  color: #D5D0C3;
}}
.memorial-polaroid-grid {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 1.2rem;
}}
.memorial-entry {{
  background: #FAF9F5;
  color: var(--ink);
  border: 3px solid var(--ink);
  box-shadow: 5px 5px 0 rgba(0, 0, 0, 0.38);
  padding: 0.8rem 0.85rem 0.9rem;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}}
.memorial-entry h3 {{
  margin: 0.35rem 0 0.2rem;
  font-family: var(--font-display);
  font-size: 1rem;
}}
.memorial-entry .memorial-meta {{
  font-family: var(--font-mono);
  font-size: 0.7rem;
  font-weight: 700;
  color: var(--crimson);
  margin-bottom: 0.35rem;
}}
.memorial-entry p {{
  margin: 0 0 0.65rem;
  font-size: 0.82rem;
  line-height: 1.38;
  color: #2B2B28;
}}
.memorial-entry-actions {{
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 0.4rem;
  margin-top: auto;
}}
.domesticated-banner {{
  width: 100%;
  padding: 0.55rem 0.7rem;
  background: #FFF0F0;
  border: 2.5px dashed var(--crimson);
  margin: 0.45rem 0;
  font-size: 0.78rem;
  line-height: 1.38;
}}
.domesticated-banner strong {{
  display: block;
  font-family: var(--font-mono);
  font-size: 0.72rem;
  color: var(--crimson);
  margin-bottom: 0.2rem;
}}
.shop-specimen .cactus-hit {{
  width: 205px;
  height: 200px;
  display: block;
  cursor: pointer;
  outline: none;
  transition: transform 0.16s ease, filter 0.18s ease;
}}
.shop-specimen .cactus-hit:hover,
.shop-specimen .cactus-hit:focus-visible {{
  transform: translateY(-4px);
  filter: drop-shadow(0 0 14px rgba(255, 224, 102, 0.95)) drop-shadow(0 0 6px rgba(255, 255, 255, 0.9));
}}
.plant-label {{
  width: 196px;
  height: 66px;
  margin-top: -16px;
  margin-bottom: 6px;
  padding: 0.5rem 0.65rem;
  box-sizing: border-box;
  overflow: hidden;
  background: #FFFFFF;
  border: 2.5px solid var(--ink);
  box-shadow: 3px 3px 0 var(--ink);
  text-align: center;
  text-decoration: none;
  color: var(--ink);
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  position: relative;
  z-index: 3;
}}
.plant-label:hover {{ background: #FFF7D6; }}
.plant-label .label-title {{
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 3;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 100%;
  font-family: var(--font-mono);
  font-weight: 700;
  font-size: var(--tag-size, 0.74rem);
  line-height: 1.24;
  letter-spacing: -0.01em;
  color: var(--ink);
}}

/* Pillar-Mounted Signs (Right Below the Stall Cover — Zero Overlap with Cacti) */
.pillar-signs-left {{
  position: absolute;
  top: 14px;
  left: 34px;
  z-index: 8;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 0.45rem;
  pointer-events: auto;
}}
.pillar-signs-right {{
  position: absolute;
  top: 14px;
  right: 34px;
  z-index: 8;
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 0.42rem;
  pointer-events: auto;
}}
.signpost-header {{
  font-family: var(--font-mono);
  font-size: 0.66rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  padding: 0.24rem 0.68rem;
  background: #FFF7D6;
  color: var(--ink);
  border: 2.5px solid var(--ink);
  box-shadow: 3px 3px 0 var(--ink);
  transform: rotate(-1.2deg);
}}
.signpost-greenhouse {{
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  font-family: var(--font-mono);
  font-size: 0.74rem;
  font-weight: 700;
  padding: 0.34rem 0.85rem 0.34rem 0.7rem;
  background: #2D6A4F;
  color: #FFFFFF;
  text-decoration: none;
  border: 2.5px solid var(--ink);
  box-shadow: 3px 3px 0 var(--ink);
  transform: rotate(-1.5deg);
  transition: transform 0.15s ease;
}}
.signpost-greenhouse:hover {{
  transform: rotate(0deg) translateX(-3px);
  background: #1F4E3B;
  color: #FFFFFF;
}}
/* Interactive Botanical Lab Overlay */
.lab-sheet {{
  position: relative;
  width: min(96vw, 1220px);
  max-height: 94dvh;
  overflow-y: auto;
  overflow-x: hidden;
  box-sizing: border-box;
  background: #FFFDF7;
  border: 3px solid #161614;
  box-shadow: 7px 7px 0 #161614;
  padding: 1.15rem 1.3rem 1.5rem;
  color: #161614;
}}
.lab-header {{
  border-bottom: 2.5px solid #161614;
  padding-bottom: 0.5rem;
  margin-bottom: 0.85rem;
}}
.lab-header h2 {{
  margin: 0;
  font-family: var(--font-mono);
  font-size: 1.05rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}}
.lab-grid {{
  display: grid;
  grid-template-columns: minmax(0, 1.05fr) minmax(0, 1.15fr);
  gap: 1rem;
  align-items: start;
  padding-top: 1.1rem;
  border-top: 2.5px dashed #161614;
  scroll-margin-top: 0.6rem;
}}
@media (max-width: 820px) {{ .lab-grid {{ grid-template-columns: 1fr; }} }}
.lab-stage {{
  position: relative;
  border: 2.5px solid #161614;
  background: #FAF8F2;
  padding: 0.55rem;
  overflow: hidden;
}}
.lab-bubble {{
  position: absolute;
  max-width: 78%;
  background: #FFFFFF;
  border: 2.5px solid #161614;
  box-shadow: 3px 3px 0 #161614;
  padding: 0.42rem 0.62rem;
  font-family: var(--font-mono);
  font-size: 0.72rem;
  font-weight: 700;
  line-height: 1.35;
  color: #161614;
  opacity: 0;
  pointer-events: none;
  transition: transform 0.28s cubic-bezier(.22,1.28,.36,1), opacity 0.24s ease;
  z-index: 4;
}}
.lab-bubble.left {{ left: 10px; top: 12px; transform: translateX(-115%); background: #FFF7D6; }}
.lab-bubble.right {{ right: 10px; bottom: 56px; transform: translateX(115%); background: #E3F2E8; }}
.lab-bubble.show {{ opacity: 1; transform: translateX(0); }}
.lab-clipboard {{
  position: relative;
  border: 2.5px solid #161614;
  background: #FFFFFF;
  box-shadow: 4px 4px 0 #161614;
  padding: 0.85rem 0.95rem;
}}
.lab-clip-top {{
  width: 110px;
  height: 18px;
  margin: -1.35rem auto 0.55rem;
  background: #D9B382;
  border: 2.5px solid #161614;
  border-radius: 4px;
}}
.lab-check-item {{
  display: flex;
  gap: 0.55rem;
  align-items: flex-start;
  padding: 0.45rem 0.5rem;
  border: 1.8px solid #161614;
  background: #FAF8F2;
  margin-bottom: 0.45rem;
  cursor: pointer;
  font-size: 0.8rem;
  line-height: 1.35;
}}
.lab-check-item.checked {{ background: #E9F6EE; border-color: #2D6A4F; }}
.lab-check-item input {{ margin-top: 0.18rem; transform: scale(1.15); cursor: pointer; }}
.lab-wild-stamp {{
  position: absolute;
  top: 16px;
  right: 16px;
  border: 4px double #C81D25;
  color: #C81D25;
  background: rgba(255, 253, 247, 0.94);
  font-family: var(--font-mono);
  font-size: 0.82rem;
  font-weight: 800;
  letter-spacing: 0.08em;
  padding: 0.28rem 0.65rem;
  transform: rotate(-11deg) scale(2.1);
  opacity: 0;
  pointer-events: none;
  transition: transform 0.26s cubic-bezier(.22,1.4,.36,1), opacity 0.2s ease;
  z-index: 6;
}}
.lab-wild-stamp.stamped {{ opacity: 1; transform: rotate(-11deg) scale(1); }}
.lab-submit-box {{
  margin-top: 0.75rem;
  padding-top: 0.65rem;
  border-top: 2px dashed #161614;
}}
.lab-submit-box input {{
  width: 100%;
  font-family: var(--font-mono);
  font-size: 0.75rem;
  border: 2px solid #161614;
  padding: 0.34rem 0.5rem;
  margin-bottom: 0.4rem;
  background: #FFFFFF;
  color: #161614;
}}
.lab-submit-btn {{
  display: inline-block;
  width: 100%;
  text-align: center;
  font-family: var(--font-mono);
  font-size: 0.8rem;
  font-weight: 700;
  padding: 0.52rem 0.8rem;
  border: 2.5px solid #161614;
  background: #E5E1D5;
  color: #66635C;
  text-decoration: none;
  pointer-events: none;
}}
.lab-submit-btn.ready {{
  background: #2D6A4F;
  color: #FFFFFF;
  box-shadow: 3px 3px 0 #161614;
  pointer-events: auto;
}}
.lab-submit-btn.ready:hover {{ background: #1F4E3B; }}
/* Cactopedia Extravaganza Promotional Poster on Right Pole */
.pole-cactopedia-poster {{
  margin-top: 0.45rem;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.14rem;
  width: 78px;
  padding: 0.34rem 0.28rem 0.38rem;
  background: #FFF3B0;
  color: #161614;
  border: 2.5px solid #161614;
  box-shadow: 3px 3px 0 #161614;
  transform: rotate(2.4deg);
  cursor: pointer;
  text-align: center;
  font-family: var(--font-mono);
  transition: transform 0.16s ease, background 0.16s ease;
  position: relative;
}}
.pole-cactopedia-poster::before {{
  content: "";
  position: absolute;
  top: -6px;
  left: 50%;
  transform: translateX(-50%);
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #C81D25;
  border: 2px solid #161614;
}}
.pole-cactopedia-poster:hover {{
  transform: rotate(0deg) scale(1.05);
  background: #FFE680;
}}
.pole-cactopedia-poster .poster-kicker {{
  display: block;
  width: 100%;
  box-sizing: border-box;
  background: #C81D25;
  color: #FFFFFF;
  font-size: 0.42rem;
  font-weight: 800;
  letter-spacing: 0.02em;
  padding: 0.07rem 0.08rem;
  white-space: nowrap;
  overflow: hidden;
}}
.pole-cactopedia-poster .poster-title {{
  font-size: 0.54rem;
  font-weight: 800;
  letter-spacing: 0.03em;
  line-height: 1.1;
  color: #161614;
}}
.pole-cactopedia-poster .poster-sub {{
  font-size: 0.44rem;
  font-weight: 700;
  color: #2D5A3D;
  line-height: 1.1;
}}
.cactopedia-species-strip {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 0.65rem;
  margin: 0.75rem 0 1rem;
}}
.cactopedia-species-card {{
  border: 2px solid #161614;
  background: #FFFFFF;
  padding: 0.5rem;
  text-align: center;
  box-shadow: 3px 3px 0 #161614;
}}
.cactopedia-xref-grid {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
  gap: 0.55rem;
  margin-top: 0.75rem;
}}
.cactopedia-xref-card {{
  border: 2px solid #161614;
  background: #FAF8F2;
  padding: 0.5rem 0.6rem;
  font-size: 0.76rem;
  line-height: 1.35;
}}
@media (min-width: 1440px) {{
  .shop-specimen {{ flex: 0 0 214px; }}
  .shop-specimen .cactus-hit {{ width: 198px; height: 184px; }}
  .plant-label {{ width: 204px; min-height: 50px; }}
  .upper-shelf-wrap .shop-specimen {{ flex: 0 0 168px; }}
  .upper-shelf-wrap .shop-specimen .cactus-hit {{ width: 154px; height: 142px; }}
  .upper-shelf-wrap .plant-label {{ width: 160px; }}
  .table-scroll {{ gap: 1.8rem; }}
}}
@media (min-width: 1800px) {{
  .shop-specimen {{ flex: 0 0 242px; }}
  .shop-specimen .cactus-hit {{ width: 224px; height: 208px; }}
  .plant-label {{ width: 230px; min-height: 54px; }}
  .table-scroll {{ gap: 2.2rem; }}
}}
@media (max-width: 768px) {{
  /* Mobile Fair: Two compact pole-mounted side shelves (Cultivars full-size LEFT, Tip Jar RIGHT); lower shelf scrolls ONLY cacti */
  .stall-panel .upper-shelf-wrap {{
    display: flex !important;
    margin-bottom: 4px;
    z-index: 15;
    pointer-events: auto;
  }}
  .upper-shelf-wrap .upper-scroll,
  .upper-shelf-ledge,
  .upper-shelf-riser {{ display: none !important; }}
  .upper-shelf-props {{
    display: flex !important;
    justify-content: space-between;
    align-items: flex-end;
    width: 100%;
    padding: 0;
    gap: 0;
    position: relative;
    z-index: 16;
    pointer-events: auto;
  }}
  .upper-shelf-props .table-cultivars-book {{
    order: 1;
    position: relative;
    padding: 0 10px 0 4px;
    border-bottom: 8px solid #F4F1E8;
    box-shadow: 0 3px 0 #161614, 0 8px 0 -2px #A47148, 0 10px 0 -2px #161614;
    border-radius: 0 3px 3px 0;
    pointer-events: auto;
    z-index: 17;
  }}
  .upper-shelf-props .table-cultivars-book svg {{ width: 92px; height: auto; display: block; }}
  .upper-shelf-props .tip-jar-link {{
    order: 2;
    position: relative;
    padding: 0 6px 0 10px;
    border-bottom: 8px solid #F4F1E8;
    box-shadow: 0 3px 0 #161614, 0 8px 0 -2px #A47148, 0 10px 0 -2px #161614;
    border-radius: 3px 0 0 3px;
    pointer-events: auto;
    z-index: 17;
  }}
  .upper-shelf-props .tip-jar-link svg {{ width: 62px; height: auto; display: block; }}
  .market-table-body > .tip-jar-link,
  .market-table-body > .table-cultivars-book {{
    display: none !important;
  }}
  .table-browse-wrap {{
    margin: 0 4px;
    pointer-events: auto;
    overflow: visible;
  }}
  .table-scroll,
  .stall-panel.two-tier .table-browse-wrap .table-scroll {{
    padding: 0.35rem 16px 0 16px !important;
    gap: 0.85rem;
    pointer-events: auto !important;
    -webkit-overflow-scrolling: touch;
    scroll-snap-type: x proximity;
    justify-content: flex-start;
  }}
  .table-scroll .shop-specimen {{
    flex: 0 0 152px;
    scroll-snap-align: center;
  }}
  .table-scroll .shop-specimen .cactus-hit {{
    width: 140px;
    height: 130px;
  }}
  .table-scroll .plant-label {{
    width: 146px;
    height: 42px;
  }}
  .table-arrow {{ display: none !important; }}
}}
@media (max-width: 720px) {{
  .pole-cactopedia-poster {{ width: 68px; padding: 0.24rem 0.18rem; }}
  .pole-cactopedia-poster .poster-kicker {{ font-size: 0.37rem; letter-spacing: 0; padding: 0.06rem 0.05rem; }}
}}
.welcome-stall-sign {{
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  font-family: var(--font-mono);
  font-size: 0.7rem;
  font-weight: 700;
  padding: 0.3rem 0.72rem;
  background: #FFF7D6;
  color: var(--ink);
  text-decoration: none;
  border: 2.5px solid var(--ink);
  box-shadow: 3px 3px 0 var(--ink);
  transform: rotate(1.4deg);
  transition: transform 0.15s ease;
}}
.welcome-stall-sign:hover {{
  transform: rotate(0deg);
  background: #FFFFFF;
  color: var(--ink);
}}
/* Right-pole compact MAP pin + Top-Down Market Map Modal */
.pole-map-btn {{
  display: inline-flex;
  flex-direction: column;
  align-items: center;
  gap: 0.22rem;
  background: #FFF7D6;
  color: var(--ink);
  border: 3px solid var(--ink);
  box-shadow: 4px 4px 0 var(--ink);
  padding: 0.35rem 0.45rem;
  font-family: var(--font-mono);
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  cursor: pointer;
  transform: rotate(1.5deg);
  transition: transform 0.14s ease, background 0.14s ease;
}}
.pole-map-btn:hover {{ background: #FFE680; transform: rotate(0deg) scale(1.04); }}
.market-map-sheet {{
  position: relative;
  width: min(96vw, 1320px);
  height: min(92dvh, 880px);
  display: flex;
  flex-direction: column;
  background: #F6ECD1;
  border: 4px solid var(--ink);
  box-shadow: 8px 8px 0 var(--ink);
  padding: 0.9rem 1.05rem;
  overflow: hidden;
}}
.market-map-head {{
  flex: 0 0 auto;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 3px solid var(--ink);
  padding-bottom: 0.45rem;
  margin-bottom: 0.7rem;
}}
.market-map-head h2 {{
  margin: 0;
  font-family: var(--font-mono);
  font-size: 0.96rem;
  letter-spacing: 0.06em;
  color: var(--ink);
}}
.market-map-viewport {{
  position: relative;
  flex: 1 1 auto;
  overflow: auto;
  border: 3px solid var(--ink);
  background: #EFE1BC;
  padding: 0.85rem;
}}
.market-map-world {{
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: stretch;
  width: 100%;
  min-width: 720px;
  margin: 0 auto;
}}
/* Seamless Gravel Road Loop: Left Spine + Right Spine + Connected Horizontal Market Lanes */
.map-gravel-bg {{
  background-color: #D9C293;
  background-image:
    radial-gradient(#B89862 1.5px, transparent 1.6px),
    radial-gradient(#EFE0BE 1.3px, transparent 1.5px),
    radial-gradient(#9B7E4E 1.2px, transparent 1.4px);
  background-size: 22px 18px, 17px 15px, 29px 23px;
  background-position: 0 0, 7px 6px, 13px 11px;
}}
.map-loop-grid {{
  position: relative;
  display: grid;
  grid-template-columns: 44px 1fr 44px;
  align-items: stretch;
  width: 100%;
}}
.map-spine-left, .map-spine-right {{
  grid-row: 1 / -1;
  position: relative;
  z-index: 2;
  border-top: 3px solid var(--ink);
  border-bottom: 3px solid var(--ink);
}}
.map-spine-left {{
  grid-column: 1;
  border-left: 3px solid var(--ink);
  border-right: 3px solid var(--ink);
}}
.map-spine-right {{
  grid-column: 3;
  border-left: 3px solid var(--ink);
  border-right: 3px solid var(--ink);
}}
.map-lanes-stack {{
  grid-column: 2;
  display: flex;
  flex-direction: column;
  gap: 0.6rem;
}}
.map-lane-block {{
  display: flex;
  flex-direction: column;
  align-items: stretch;
}}
.map-stall-row {{
  display: flex;
  flex-wrap: nowrap;
  justify-content: space-evenly;
  align-items: flex-end;
  gap: 0.75rem;
  padding: 0 0.85rem;
}}
.map-stall-row.south-row {{ align-items: flex-start; }}
.map-horiz-lane {{
  height: 46px;
  margin: 0 -6px;
  border-top: 3px solid var(--ink);
  border-bottom: 3px solid var(--ink);
  position: relative;
  z-index: 3;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 0.85rem;
}}
.map-road-pill {{
  font-family: var(--font-mono);
  font-size: 0.6rem;
  font-weight: 700;
  letter-spacing: 0.06em;
  color: #161614;
  background: #FFFFFF;
  border: 2px solid #161614;
  padding: 0.06rem 0.38rem;
  white-space: nowrap;
  position: relative;
  z-index: 4;
}}
.map-verge-strip {{
  display: flex;
  justify-content: space-around;
  align-items: center;
  gap: 0.8rem;
  padding: 0.45rem 0.6rem;
  pointer-events: none;
}}
.map-prop-item {{
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
}}
.map-prop-caption {{
  font-family: var(--font-mono);
  font-size: 0.56rem;
  font-weight: 700;
  color: #161614;
  background: #FFFFFF;
  border: 1.5px solid #161614;
  padding: 0.05rem 0.3rem;
  white-space: nowrap;
}}
/* Consistent Wide-Storefront Stalls: LONG side (214px) flush along the gravel lane, shallow depth (84px) */
.map-stall-tile {{
  width: 214px;
  height: 84px;
  flex: 0 0 214px;
  display: flex;
  align-items: stretch;
  text-align: left;
  background: #FFFFFF;
  border: 3px solid var(--ink);
  box-shadow: 3px 3px 0 var(--ink);
  padding: 0;
  cursor: pointer;
  font-family: var(--font-mono);
  color: #161614;
  transition: transform 0.12s ease, box-shadow 0.12s ease;
  overflow: visible;
  position: relative;
  z-index: 4;
}}
.map-stall-tile.face-south {{ flex-direction: column-reverse; margin-bottom: -3px; }}
.map-stall-tile.face-north {{ flex-direction: column; margin-top: -3px; }}
.map-stall-tile:hover {{ transform: translateY(-2px); box-shadow: 4px 5px 0 var(--ink); z-index: 7; }}
.map-stall-tile.active {{ display: flex !important; outline: 3px solid var(--crimson); outline-offset: 2px; z-index: 6; }}
.map-stall-tile.selected-plot {{ outline: 3px solid #161614; outline-offset: 2px; z-index: 6; }}
.map-stall-roof {{
  height: 20px;
  flex: 0 0 20px;
  background: repeating-linear-gradient(90deg, var(--slat-accent, #2D6A4F) 0 13px, #FFFFFF 13px 26px);
  position: relative;
}}
.map-stall-tile.face-south .map-stall-roof {{ border-top: 3px solid var(--ink); box-shadow: 0 4px 0 rgba(22,22,20,0.16); }}
.map-stall-tile.face-north .map-stall-roof {{ border-bottom: 3px solid var(--ink); box-shadow: 0 -4px 0 rgba(22,22,20,0.16); }}
/* Protruding wooden display counter running along the LONG road-facing edge */
.map-stall-tile.face-south .map-stall-roof::after,
.map-stall-tile.face-north .map-stall-roof::after {{
  content: "";
  position: absolute;
  left: 16px;
  right: 16px;
  height: 6px;
  background: #C48B57;
  border: 2px solid #161614;
}}
.map-stall-tile.face-south .map-stall-roof::after {{ bottom: -7px; }}
.map-stall-tile.face-north .map-stall-roof::after {{ top: -7px; }}
.map-stall-body {{
  flex: 1 1 auto;
  padding: 0.3rem 0.55rem;
  display: flex;
  flex-direction: column;
  justify-content: center;
  background: #FFFFFF;
  min-width: 0;
}}
.map-plot-num {{
  display: inline-block;
  align-self: flex-start;
  font-size: 0.56rem;
  font-weight: 700;
  background: #161614;
  color: #FFFFFF;
  padding: 0.03rem 0.28rem;
  margin-bottom: 0.14rem;
}}
.map-stall-name-link {{
  display: block;
  font-family: var(--font-mono);
  font-weight: 700;
  font-size: 0.8rem;
  line-height: 1.2;
  color: #161614;
  background: none;
  border: none;
  padding: 0;
  margin: 0 0 0.12rem;
  text-decoration: underline;
  text-decoration-thickness: 2px;
  text-underline-offset: 2px;
  cursor: pointer;
  text-align: left;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}}
.map-stall-name-link:hover {{ color: var(--crimson); }}
.map-stall-meta {{ font-size: 0.64rem; color: #3D3A34; display: block; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.map-stall-empty {{
  background: #FFFDF7;
  border: 3px dashed #161614;
  box-shadow: none;
}}
.map-stall-empty:hover {{ background: #FFFFFF; box-shadow: 3px 3px 0 var(--ink); }}
.map-stall-empty .map-stall-roof {{
  background: repeating-linear-gradient(135deg, #E2CFA3 0 7px, #FFFFFF 7px 14px);
}}
.map-stall-empty .map-stall-roof::after {{ display: none; }}
#map-walker {{
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
  width: 38px;
  height: 38px;
  z-index: 20;
  pointer-events: none;
  transition: top 0.42s cubic-bezier(.22,.8,.36,1), left 0.42s cubic-bezier(.22,.8,.36,1);
  filter: drop-shadow(0 3px 0 rgba(22,22,20,0.35));
}}
.map-popup-bar {{
  flex: 0 0 auto;
  margin-top: 0.65rem;
  background: #FFFFFF;
  border: 3px solid var(--ink);
  box-shadow: 4px 4px 0 var(--ink);
  padding: 0.6rem 0.85rem;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.65rem;
  font-family: var(--font-mono);
}}
.map-popup-info {{ flex: 1 1 280px; }}
.map-popup-title {{ font-weight: 700; font-size: 0.86rem; color: #161614; }}
.map-popup-desc {{ font-family: var(--font-display); font-size: 0.84rem; color: #161614; margin: 0.18rem 0 0; line-height: 1.38; }}

/* Attractions Catalogue (Zero-Server Client-Side Search Overlay) */
.catalogue-sheet {{
  position: relative;
  width: min(96vw, 1240px);
  height: min(92dvh, 860px);
  display: flex;
  flex-direction: column;
  background: #FFFDF7;
  border: 4px solid var(--ink);
  box-shadow: 8px 8px 0 var(--ink);
  padding: 0.9rem 1.05rem;
}}
.catalogue-filters {{
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
  margin-bottom: 0.7rem;
  font-family: var(--font-mono);
}}
.catalogue-filters input, .catalogue-filters select {{
  font-family: var(--font-mono);
  font-size: 0.76rem;
  border: 2.5px solid #161614;
  background: #FFFFFF;
  color: #161614;
  padding: 0.36rem 0.5rem;
}}
.catalogue-filters input {{ flex: 2 1 200px; }}
.catalogue-filters select {{ flex: 1 1 115px; }}
.catalogue-results {{
  flex: 1 1 auto;
  overflow-y: auto;
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  gap: 0.7rem;
  align-content: start;
  padding-right: 0.2rem;
}}
.cat-card {{
  background: #FAF8F2;
  border: 2.5px solid #161614;
  box-shadow: 3px 3px 0 #161614;
  padding: 0.6rem 0.7rem;
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
  color: #161614;
}}
.cat-card-meta {{ font-family: var(--font-mono); font-size: 0.64rem; color: #3D3A34; font-weight: 700; }}
.cat-card-title {{ font-family: var(--font-mono); font-size: 0.82rem; font-weight: 700; margin: 0; color: #161614; }}
.cat-card-desc {{ font-size: 0.8rem; margin: 0; line-height: 1.35; color: #161614; }}
.cat-card-actions {{ display: flex; flex-wrap: wrap; gap: 0.35rem; margin-top: auto; padding-top: 0.3rem; }}

@media (max-width: 720px) {{
  .market-map-sheet {{ width: 96vw; height: 93dvh; padding: 0.6rem; }}
  .market-map-world {{ min-width: 520px; }}
  .map-stall-tile {{ width: 176px; flex: 0 0 176px; height: 78px; }}
  .stall-cover-plaque {{ padding: 0.28rem 0.7rem; }}
  .shop-name-link {{ font-size: 1.05rem; }}
  .stall-cover-sub {{ font-size: 0.66rem; }}
  .pillar-signs-left {{ left: 6px; top: 8px; gap: 0.3rem; }}
  .pillar-signs-right {{ right: 6px; top: 8px; }}
  .signpost-greenhouse, .welcome-stall-sign {{ font-size: 0.62rem; padding: 0.24rem 0.42rem; }}
  .pole-map-btn {{ font-size: 0.64rem; padding: 0.28rem 0.36rem; }}
  .newspaper-sheet {{ width: 96vw; height: 92dvh; padding: 0.85rem; }}
  .newspaper-page {{ column-count: 1 !important; }}
  .book-topbar {{ padding: 0.35rem 0.6rem; font-size: 0.68rem; }}
  .book-pager {{ padding: 0.35rem 0.6rem; }}
}}

.signpost-slat {{
  font-family: var(--font-mono);
  font-size: 0.72rem;
  font-weight: 700;
  padding: 0.32rem 0.82rem;
  background: var(--slat-accent, var(--sage));
  color: #FFFFFF;
  border: 2.5px solid var(--ink);
  box-shadow: 3px 3px 0 var(--ink);
  cursor: pointer;
  text-align: right;
  transition: transform 0.14s ease, filter 0.14s ease;
}}
.signpost-slat:nth-of-type(odd) {{ transform: rotate(1.2deg); }}
.signpost-slat:nth-of-type(even) {{ transform: rotate(-1.4deg); }}
.signpost-slat:hover {{
  transform: rotate(0deg) translateX(3px);
  filter: brightness(1.08);
}}
.signpost-slat.active {{
  display: none;
}}

/* Larger Back-View Character standing right in front of the table */
.market-walker {{
  position: fixed;
  bottom: 34px;
  left: 42%;
  transform: translateX(-50%);
  z-index: 28;
  transition: left 0.48s cubic-bezier(0.22, 1, 0.36, 1);
  pointer-events: none;
  display: flex;
  flex-direction: column;
  align-items: center;
}}
.walker-bubble {{
  background: #FFFFFF;
  border: 2.5px solid var(--ink);
  box-shadow: 4px 4px 0 var(--ink);
  padding: 0.45rem 0.8rem;
  font-family: var(--font-body);
  font-size: 0.82rem;
  line-height: 1.35;
  color: var(--ink);
  margin-bottom: 6px;
  max-width: 340px;
  text-align: left;
  opacity: 0;
  transform: translateY(6px);
  transition: opacity 0.18s ease, transform 0.18s ease;
  pointer-events: none;
}}
.walker-bubble.show {{ opacity: 1; transform: translateY(0); pointer-events: auto; }}
.walker-bubble .ouch-prefix {{
  font-family: var(--font-mono);
  font-size: 0.72rem;
  font-weight: 700;
  color: var(--crimson);
  display: block;
  margin-bottom: 0.15rem;
}}
.walker-avatar {{
  cursor: pointer;
  pointer-events: auto;
  filter: drop-shadow(3px 3px 0 rgba(22, 22, 20, 0.22));
}}
@keyframes walkerTickle {{
  0%, 100% {{ transform: rotate(0deg); }}
  30% {{ transform: rotate(-7deg) translateY(-5px); }}
  70% {{ transform: rotate(7deg) translateY(-5px); }}
}}
@keyframes walkerScratch {{
  0%, 100% {{ transform: translateY(0); }}
  30% {{ transform: translateY(-16px) rotate(-8deg); }}
  65% {{ transform: translateY(2px) rotate(6deg); }}
}}
@keyframes walkerBleed {{
  0%, 100% {{ transform: translateY(0) scale(1); }}
  25% {{ transform: translateY(-26px) rotate(-14deg) scale(1.08); }}
  55% {{ transform: translateY(-6px) rotate(12deg); }}
  80% {{ transform: translateY(-12px) rotate(-6deg); }}
}}
@keyframes walkerImpaled {{
  0% {{ transform: translateY(0) rotate(0deg); }}
  25% {{ transform: translateY(-36px) rotate(-24deg) scale(1.12); }}
  50% {{ transform: translateY(-18px) rotate(22deg) scale(1.08); }}
  75% {{ transform: translateY(-26px) rotate(-12deg); }}
  100% {{ transform: translateY(0) rotate(0deg); }}
}}
.market-walker.hurt-1 .walker-avatar {{ animation: walkerTickle 0.55s ease; }}
.market-walker.hurt-2 .walker-avatar {{ animation: walkerScratch 0.6s ease; }}
.market-walker.hurt-3 .walker-avatar {{ animation: walkerBleed 0.75s ease; }}
.market-walker.hurt-4 .walker-avatar {{ animation: walkerImpaled 0.9s ease; }}

/* Illustrated SVG Woven Basket (Drop Target) */
.basket-dock {{
  position: fixed;
  bottom: 56px;
  right: 24px;
  z-index: 35;
  display: flex;
  flex-direction: column;
  align-items: center;
  pointer-events: auto;
}}
.basket-trigger {{
  background: transparent;
  border: none;
  padding: 0;
  cursor: pointer;
  position: relative;
  transition: transform 0.18s ease;
}}
.basket-trigger:hover {{ transform: translateY(-3px) scale(1.04); }}
.basket-trigger.drag-over {{ transform: scale(1.16) rotate(-4deg); }}
@keyframes basketHop {{
  0%, 100% {{ transform: scale(1); }}
  45% {{ transform: scale(1.15) rotate(-5deg); }}
}}
.basket-trigger.hop {{ animation: basketHop 0.42s ease; }}
.basket-badge {{
  position: absolute;
  top: 2px;
  right: 2px;
  min-width: 24px;
  height: 24px;
  padding: 0 5px;
  border-radius: 999px;
  background: var(--crimson);
  color: #FFFFFF;
  border: 2.5px solid var(--ink);
  font-family: var(--font-mono);
  font-size: 0.74rem;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
}}
.basket-hint {{
  font-family: var(--font-mono);
  font-size: 0.64rem;
  font-weight: 700;
  background: #FFFFFF;
  border: 2px solid var(--ink);
  padding: 0.14rem 0.45rem;
  margin-top: -2px;
  box-shadow: 2px 2px 0 var(--ink);
  text-align: center;
  white-space: nowrap;
}}
.basket-drawer {{
  display: none;
  width: 316px;
  max-height: 54vh;
  overflow-y: auto;
  background: #FFFFFF;
  border: 3px solid var(--ink);
  box-shadow: 6px 6px 0 var(--ink);
  padding: 0.8rem;
  margin-bottom: 0.5rem;
}}
.basket-gift-box {{
  margin-top: 0.55rem;
  padding: 0.45rem 0.55rem;
  background: #FFF9EC;
  border: 2px dashed var(--ink);
  font-family: var(--font-mono);
  font-size: 0.72rem;
}}
.basket-gift-toggle {{
  display: flex;
  align-items: center;
  gap: 0.45rem;
  cursor: pointer;
  font-weight: 700;
  color: var(--ink);
}}
.basket-gift-toggle input {{
  accent-color: var(--crimson);
  width: 15px;
  height: 15px;
  cursor: pointer;
}}
.basket-gift-from {{
  display: none;
  width: 100%;
  margin-top: 0.4rem;
  padding: 0.28rem 0.45rem;
  font-family: var(--font-mono);
  font-size: 0.72rem;
  border: 2px solid var(--ink);
  background: #FFFFFF;
}}
.basket-gift-box.is-gift .basket-gift-from {{ display: block; }}
.basket-gift-actions {{
  display: none;
  flex-direction: column;
  gap: 0.35rem;
  margin-top: 0.45rem;
}}
.basket-gift-actions.show {{ display: flex; }}
.basket-gift-btn {{
  width: 100%;
  padding: 0.48rem 0.65rem;
  background: var(--crimson);
  color: #FFFFFF;
  border: 2.5px solid var(--ink);
  box-shadow: 3px 3px 0 var(--ink);
  font-family: var(--font-mono);
  font-size: 0.74rem;
  font-weight: 700;
  cursor: pointer;
  text-align: center;
  text-decoration: none;
}}
.basket-gift-btn:hover:not(:disabled) {{ background: #A0151C; color: #FFFFFF; }}
.basket-gift-btn:disabled {{ opacity: 0.45; cursor: not-allowed; box-shadow: none; }}
.basket-gift-preview {{
  display: block;
  width: 100%;
  padding: 0.34rem 0.5rem;
  background: #FFF7D6;
  color: var(--ink);
  border: 2px solid var(--ink);
  font-family: var(--font-mono);
  font-size: 0.7rem;
  font-weight: 700;
  text-align: center;
  text-decoration: none;
}}
.basket-gift-preview:hover {{ background: #FFFFFF; }}
.basket-drawer.open {{ display: block; }}
.basket-drawer h3 {{
  margin: 0 0 0.45rem;
  font-family: var(--font-mono);
  font-size: 0.82rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
}}
.basket-list {{ list-style: none; padding: 0; margin: 0; }}
.basket-list li {{
  display: flex;
  justify-content: space-between;
  align-items: start;
  gap: 0.5rem;
  padding: 0.4rem 0;
  border-bottom: 1px dashed rgba(22, 22, 20, 0.25);
  font-size: 0.82rem;
}}
.basket-remove {{
  border: 1.5px solid var(--ink);
  background: #FFFFFF;
  font-family: var(--font-mono);
  font-size: 0.7rem;
  cursor: pointer;
  padding: 0.1rem 0.35rem;
}}
.basket-footer {{
  margin-top: 0.65rem;
  display: flex;
  gap: 0.45rem;
}}
.basket-download-all {{
  flex: 1 1 auto;
  font-family: var(--font-mono);
  font-size: 0.74rem;
  font-weight: 700;
  padding: 0.45rem 0.7rem;
  border: 2px solid var(--ink);
  background: var(--sage);
  color: #FFFFFF;
  cursor: pointer;
  box-shadow: 2px 2px 0 var(--ink);
}}
.basket-download-all:hover:not(:disabled) {{ background: var(--ink); }}
.basket-download-all:disabled {{ opacity: 0.45; cursor: not-allowed; box-shadow: none; }}
.basket-thanks {{
  display: none;
  margin-top: 0.65rem;
  padding: 0.65rem 0.75rem;
  background: #FFF7D6;
  border: 2px dashed var(--sage);
  font-size: 0.78rem;
  line-height: 1.4;
  color: var(--ink);
}}
.basket-thanks.show {{ display: block; }}
.basket-thanks strong {{
  display: block;
  font-family: var(--font-mono);
  font-size: 0.74rem;
  color: var(--sage);
  margin-bottom: 0.2rem;
}}

/* Ultra-Slim Bottom Footer Bar: Service Links & Feeds Only */
.market-bottom-bar {{
  flex: 0 0 auto;
  width: 100%;
  background: #FFFFFF;
  border-top: 2.5px solid var(--ink);
  padding: 0.3rem 1rem;
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  align-items: center;
  gap: 0.65rem;
  position: relative;
  z-index: 30;
  font-family: var(--font-mono);
  font-size: 0.7rem;
}}
.bottom-service-links a {{
  color: var(--ink);
  text-decoration: none;
  margin: 0 0.45rem;
  border-bottom: 1px dashed var(--sage);
}}
.bottom-service-links a:hover {{ color: var(--crimson); background: none; }}

/* ==========================================================================
   Single-Page Physical Object Overlays (Newspaper, Tip Jar, Botanical Book, Receipt)
   ========================================================================== */
dialog.cactus-modal {{
  padding: 0;
  border: none;
  background: transparent;
  max-width: min(96vw, 1360px);
  max-height: 94dvh;
  overflow: visible;
}}
dialog.cactus-modal::backdrop {{
  background: rgba(22, 22, 20, 0.58);
  backdrop-filter: blur(2px);
}}
.modal-close-btn {{
  position: absolute;
  top: 10px;
  right: 10px;
  width: 34px;
  height: 34px;
  border-radius: 999px;
  border: 2.5px solid var(--ink);
  background: #FFFFFF;
  color: var(--ink);
  font-family: var(--font-mono);
  font-size: 0.95rem;
  font-weight: 700;
  cursor: pointer;
  box-shadow: 2px 2px 0 var(--ink);
  z-index: 10;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}}
.modal-close-btn:hover {{ background: #FFF3B0; }}

/* 1. THE CACTUS GAZETTE (Folded Newspaper with Page Flipping) */
.newspaper-sheet {{
  position: relative;
  width: min(95vw, 1180px);
  height: min(90dvh, 840px);
  background: #FAF8F2;
  border: 3px solid var(--ink);
  box-shadow: 8px 8px 0 var(--ink);
  padding: 1.25rem 1.8rem 1.1rem;
  display: flex;
  flex-direction: column;
}}
.gazette-vignette {{
  break-inside: avoid;
  margin: 0.75rem 0;
  padding: 0.65rem 0.7rem;
  border: 2px dashed var(--ink);
  background: #F3EFE3;
  text-align: center;
}}
.gazette-vignette svg {{
  display: block;
  margin: 0 auto 0.35rem;
  max-width: 100%;
  height: auto;
}}
.gazette-vignette figcaption {{
  font-family: var(--font-mono);
  font-size: 0.67rem;
  line-height: 1.35;
  color: var(--sage);
}}
.guide-placeholder-card {{
  position: relative;
  width: min(920px, 94vw);
  max-height: 94dvh;
  overflow-y: auto;
  background: #FFFDF7;
  border: 3.5px dashed var(--ink);
  box-shadow: 8px 8px 0 var(--ink);
  padding: 1.4rem 1.6rem 1.5rem;
}}
.guide-draft-badge {{
  display: inline-block;
  font-family: var(--font-mono);
  font-size: 0.68rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  background: #FFF3B0;
  border: 2px solid var(--ink);
  padding: 0.18rem 0.55rem;
  margin-bottom: 0.55rem;
}}
.guide-wire-steps {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
  gap: 0.7rem;
  margin: 0.9rem 0 1.1rem;
}}
.guide-wire-box {{
  border: 2px dashed var(--sage);
  background: #FAF8F2;
  padding: 0.65rem 0.75rem;
  font-size: 0.8rem;
  line-height: 1.38;
}}
.guide-wire-box strong {{
  display: block;
  font-family: var(--font-mono);
  font-size: 0.72rem;
  color: var(--sage);
  margin-bottom: 0.2rem;
}}
.newspaper-masthead {{
  text-align: center;
  border-top: 4px double var(--ink);
  border-bottom: 4px double var(--ink);
  padding: 0.45rem 0;
  margin-bottom: 0.9rem;
}}
.newspaper-masthead h2 {{
  margin: 0;
  font-family: var(--font-display);
  font-size: 2rem;
  letter-spacing: 0.1em;
}}
.newspaper-meta {{
  font-family: var(--font-mono);
  font-size: 0.7rem;
  color: var(--sage);
  display: flex;
  justify-content: space-between;
  margin-top: 0.25rem;
}}
.newspaper-body-wrap {{
  flex: 1 1 auto;
  min-height: 0;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}}
#gazette-pages {{
  flex: 1 1 auto;
  min-height: 0;
  position: relative;
}}
.newspaper-page {{
  display: none;
  flex-direction: column;
  gap: 0.6rem;
  font-size: 0.87rem;
  line-height: 1.46;
}}
.newspaper-page.active {{ display: flex; }}
.newspaper-page.allow-scroll {{
  height: 100%;
  overflow-y: auto;
  padding-right: 0.25rem;
}}
.gazette-flow-2col {{
  column-count: 2;
  column-gap: 2rem;
  column-rule: 1px solid rgba(22, 22, 20, 0.25);
}}
@media (max-width: 700px) {{ .gazette-flow-2col {{ column-count: 1; }} }}
.gazette-hort-svg {{
  display: block;
  width: auto;
  max-width: 100%;
  max-height: min(44dvh, 410px);
  height: auto;
  margin: 0 auto;
}}
.newspaper-page h3 {{
  margin: 0 0 0.45rem;
  font-size: 1.2rem;
  border-bottom: 1.5px solid var(--ink);
  padding-bottom: 0.2rem;
}}
.newspaper-page p, .newspaper-page ul {{
  margin: 0 0 0.55rem;
}}
.newspaper-page ul {{
  padding-left: 1.15rem;
}}
.newspaper-page li {{
  margin-bottom: 0.3rem;
}}
.newspaper-pager {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 0.5rem;
  border-top: 2px solid var(--ink);
  padding-top: 0.75rem;
  margin-top: 0.85rem;
  font-family: var(--font-mono);
  font-size: 0.76rem;
}}
.paper-btn {{
  font-family: var(--font-mono);
  font-size: 0.75rem;
  font-weight: 700;
  padding: 0.35rem 0.75rem;
  border: 2px solid var(--ink);
  background: #FFFFFF;
  color: var(--ink);
  cursor: pointer;
  box-shadow: 2px 2px 0 var(--ink);
}}
.paper-btn:hover:not(:disabled):not(.active) {{ background: #FFF3B0; }}
.paper-btn.active {{ background: var(--ink); color: #FFFFFF; }}
.paper-btn:disabled {{ opacity: 0.4; cursor: not-allowed; box-shadow: none; }}

/* 2. CLOSE-UP TIP JAR (Coins, Buttons, Bottle Caps, Notes, Pins) */
.jar-closeup-card {{
  position: relative;
  width: min(94vw, 980px);
  max-height: 94dvh;
  background: #FFFFFF;
  border: 3px solid var(--ink);
  box-shadow: 8px 8px 0 var(--ink);
  padding: 1.4rem 1.6rem;
  display: grid;
  grid-template-columns: 270px 1fr;
  gap: 1.4rem;
  align-items: center;
  overflow-y: auto;
}}
@media (max-width: 680px) {{ .jar-closeup-card {{ grid-template-columns: 1fr; }} .cultivar-empty-grid {{ grid-template-columns: 1fr !important; }} }}
.jar-item-hit {{ cursor: pointer; transition: transform 0.16s ease; transform-box: fill-box; transform-origin: center; }}
.jar-item-hit:hover {{ transform: scale(1.12); }}
.jar-items-list {{
  list-style: none;
  padding: 0;
  margin: 0.6rem 0 0;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}}
.jar-items-list li {{
  padding: 0.5rem 0.7rem;
  border: 2px solid var(--ink);
  background: #FAF8F2;
  font-size: 0.84rem;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 0.7rem;
  transition: background 0.15s ease, transform 0.15s ease;
}}
.jar-mini-icon {{
  flex: 0 0 32px;
  width: 32px;
  height: 32px;
  display: block;
}}
.jar-items-list li.highlight, .jar-items-list li:hover {{
  background: #FFF3B0;
  transform: translateX(3px);
}}
.jar-items-list strong {{ font-family: var(--font-mono); font-size: 0.78rem; color: var(--sage); }}

/* 3. DEDICATED AUTO-PAGINATED BOTANICAL FIELD-GUIDE BOOK (Zero Scrollbars, Desktop Spread / Phone Single Page) */
html:has(body.book-page), body.book-page {{
  height: 100dvh;
  max-height: 100dvh;
  overflow: hidden;
  margin: 0;
  padding: 0;
}}
body.book-page {{
  background: linear-gradient(180deg, #4FB3F6 0%, #9ED8FB 45%, #DCF2FF 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1rem;
}}
body.book-page main {{
  width: 100%;
  max-width: 1020px;
  height: min(92dvh, 720px);
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
}}
body.book-page header.site-header,
body.book-page footer.site-footer {{
  display: none;
}}
.botanical-book-shell {{
  flex: 1 1 auto;
  min-height: 0;
  display: flex;
  flex-direction: column;
  background: #FCFBF7;
  border: 3.5px solid var(--ink);
  box-shadow: 10px 10px 0 var(--ink);
  position: relative;
  overflow: hidden;
}}
.book-topbar {{
  flex: 0 0 auto;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 0.75rem;
  padding: 0.55rem 1.1rem;
  border-bottom: 2px solid var(--ink);
  background: #F5F2E8;
  font-family: var(--font-mono);
  font-size: 0.74rem;
}}
.close-book-btn {{
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  font-family: var(--font-mono);
  font-size: 0.74rem;
  font-weight: 700;
  padding: 0.32rem 0.75rem;
  border: 2px solid var(--ink);
  background: #FFF3B0;
  color: var(--ink);
  text-decoration: none;
  box-shadow: 2px 2px 0 var(--ink);
}}
.close-book-btn:hover {{ background: #FFFFFF; color: var(--crimson); }}
.book-spread {{
  flex: 1 1 auto;
  min-height: 0;
  display: grid;
  grid-template-columns: 1fr 1fr;
  overflow: hidden;
}}
.book-slot {{
  min-height: 0;
  padding: 1.2rem 1.5rem;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  position: relative;
}}
.book-slot.left-slot {{
  border-right: 3px double var(--ink);
  background: linear-gradient(90deg, #FCFBF7 93%, rgba(22, 22, 20, 0.08) 100%);
}}
.book-slot.right-slot {{
  background: linear-gradient(90deg, rgba(22, 22, 20, 0.06) 0%, #FCFBF7 7%);
}}
.book-slot-body {{
  flex: 1 1 auto;
  min-height: 0;
  overflow: hidden;
}}
.book-page-num {{
  flex: 0 0 auto;
  text-align: center;
  font-family: var(--font-mono);
  font-size: 0.7rem;
  color: var(--sage);
  padding-top: 0.45rem;
}}
@media (max-width: 820px) {{
  body.book-page {{ padding: 0.5rem; }}
  body.book-page main {{ height: 96dvh; }}
  .book-spread {{ grid-template-columns: 1fr; }}
  .book-slot.left-slot {{ border-right: none; background: #FCFBF7; }}
  .book-slot.right-slot {{ display: none; }}
}}
.book-pager {{
  flex: 0 0 auto;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 0.5rem;
  padding: 0.55rem 1.1rem;
  border-top: 2px solid var(--ink);
  background: #F5F2E8;
  font-family: var(--font-mono);
  font-size: 0.74rem;
}}
.plate-frame {{
  width: 100%;
  max-width: 215px;
  border: 2px solid var(--ink);
  padding: 0.35rem;
  background: #FFFFFF;
  margin: 0 auto 0.6rem;
  text-align: center;
}}
.plate-sketch {{
  filter: grayscale(0.88) sepia(0.28) contrast(1.18);
  max-width: 100%;
  height: auto;
}}
.botanical-props {{
  width: 100%;
  border-collapse: collapse;
  font-family: var(--font-mono);
  font-size: 0.7rem;
  margin-bottom: 0.6rem;
}}
.botanical-props td {{
  padding: 0.22rem 0.3rem;
  border-bottom: 1px dashed rgba(22, 22, 20, 0.25);
  word-break: break-word;
}}
.botanical-props td:first-child {{ font-weight: 700; color: var(--sage); width: 28%; }}
.book-actions {{
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem;
  width: 100%;
  margin-top: 0.25rem;
}}
.book-section-rule {{
  border: none;
  border-top: 1.5px dashed var(--ink);
  margin: 0.85rem 0;
}}
.book-source-hidden {{ display: none; }}

/* Observations in the Wild (Rejection Field Sketches in Botanical Book) */
.wild-obs-card {{
  display: flex;
  align-items: flex-start;
  gap: 0.7rem;
  padding: 0.55rem 0.65rem;
  border: 2px solid var(--ink);
  background: #FFFFFF;
  margin-bottom: 0.55rem;
  box-shadow: 3px 3px 0 rgba(22, 22, 20, 0.15);
}}
.wild-obs-meta {{
  font-family: var(--font-mono);
  font-size: 0.68rem;
  font-weight: 700;
  color: var(--crimson);
  margin-bottom: 0.2rem;
}}
.wild-obs-quote {{
  margin: 0;
  font-size: 0.82rem;
  line-height: 1.38;
  font-style: italic;
}}
.wild-obs-note {{
  margin: 0.22rem 0 0;
  font-family: var(--font-mono);
  font-size: 0.66rem;
  color: var(--sage);
}}

/* 4. LONG SCROLLABLE THERMAL/PAPER NURSERY RECEIPT (Machines, License & Credits) */
.receipt-wrap {{
  position: relative;
  width: min(92vw, 560px);
  max-height: 94dvh;
  background: #FFFFFF;
  border-left: 2.5px solid var(--ink);
  border-right: 2.5px solid var(--ink);
  box-shadow: 8px 8px 0 rgba(22, 22, 20, 0.32);
  display: flex;
  flex-direction: column;
}}
.receipt-zig {{
  height: 12px;
  width: 100%;
  background: linear-gradient(135deg, #FFFFFF 50%, transparent 50%),
              linear-gradient(225deg, #FFFFFF 50%, transparent 50%);
  background-size: 16px 16px;
  flex: 0 0 auto;
}}
.receipt-body {{
  overflow-y: auto;
  padding: 1.2rem 1.35rem 1.5rem;
  font-family: var(--font-mono);
  font-size: 0.76rem;
  line-height: 1.55;
  color: var(--ink);
}}
.receipt-rule {{
  border: none;
  border-top: 1.5px dashed var(--ink);
  margin: 0.85rem 0;
}}
.receipt-row {{
  display: flex;
  justify-content: space-between;
  gap: 0.5rem;
  margin-bottom: 0.3rem;
}}
.receipt-code {{
  display: block;
  background: #F4F4F0;
  border: 1px dashed var(--ink);
  padding: 0.45rem 0.55rem;
  font-size: 0.7rem;
  overflow-x: auto;
  margin: 0.45rem 0;
}}
.work-hero {{ display: grid; grid-template-columns: minmax(220px, 280px) 1fr; gap: 2rem; align-items: start; }}
@media (max-width: 700px) {{ .work-hero {{ grid-template-columns: 1fr; }} }}
.work-hero img {{ width: 100%; border: 2.5px solid var(--ink); box-shadow: 6px 6px 0 var(--ink); }}

/* Bleed Scale Micro-Feedback Bar */
.bleed-bar {{ display: flex; flex-wrap: wrap; gap: 0.6rem; margin-top: 0.8rem; }}
.bleed-btn {{
  font-family: var(--font-mono);
  font-size: 0.8rem;
  padding: 0.45rem 0.8rem;
  border: 2px solid var(--ink);
  background: var(--cream);
  color: var(--ink);
  text-decoration: none;
  font-weight: 700;
}}
.bleed-btn:hover {{ background: var(--crimson); color: var(--cream); border-color: var(--crimson); }}

/* Animated Spreading Cactus Cluster (Compact Botanical Stamp Scale) */
.cactus-cluster {{
  display: flex;
  flex-wrap: wrap;
  gap: 0.65rem;
  align-items: flex-end;
  padding: 0.6rem;
  border: 2px dashed var(--sage);
  background: rgba(45, 90, 61, 0.06);
}}
.cactus-pad {{
  display: flex;
  flex-direction: column;
  align-items: center;
  text-decoration: none;
  color: var(--ink);
  padding: 0.42rem 0.55rem;
  border: 2px solid var(--ink);
  background: var(--cream);
  min-width: 112px;
}}
.cactus-pad svg {{ width: 48px; height: 48px; }}
.cactus-pad .pad-label {{ font-family: var(--font-mono); font-size: 0.7rem; font-weight: 700; margin-top: 0.2rem; text-align: center; }}
.cactus-pad .pad-count {{ font-family: var(--font-mono); font-size: 0.64rem; color: var(--sage); text-align: center; }}

@keyframes swaySoft {{
  0%, 100% {{ transform: rotate(-2deg); }}
  50% {{ transform: rotate(2deg); }}
}}
@keyframes padPulse {{
  0%, 100% {{ transform: scale(1); }}
  50% {{ transform: scale(1.06); }}
}}
@keyframes bloomPop {{
  0%, 100% {{ transform: translateY(0) scale(1); }}
  50% {{ transform: translateY(-4px) scale(1.07); }}
}}
@keyframes bleedDrip {{
  0%, 100% {{ transform: translateY(0); opacity: 1; }}
  70% {{ transform: translateY(5px); opacity: 0.85; }}
}}
.anim-sway-soft svg {{ animation: swaySoft 3.6s ease-in-out infinite; transform-origin: bottom center; }}
.anim-pad-pulse svg {{ animation: padPulse 2.8s ease-in-out infinite; }}
.anim-bloom-pop svg {{ animation: bloomPop 2.4s ease-in-out infinite; }}
.anim-bleed-drip svg {{ animation: bleedDrip 2.1s ease-in-out infinite; }}

@media (prefers-reduced-motion: reduce) {{
  .cactus-pad svg, .sky-sun .sun-rays, .market-walker .walker-avatar, .basket-btn, .horizon-cameo {{ animation: none !important; }}
  .stalls-viewport {{ scroll-behavior: auto; }}
  .market-walker {{ transition: none !important; }}
}}
footer.site-footer {{
  border-top: 2px solid var(--ink);
  max-width: 960px;
  margin: 2rem auto 0;
  padding: 1rem 1.5rem 2rem;
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 0.75rem;
  font-family: var(--font-mono);
  font-size: 0.74rem;
  color: var(--sage);
}}
footer.site-footer .service-links a {{
  margin-left: 0.85rem;
  color: var(--ink);
  text-decoration: none;
  border-bottom: 1px dashed var(--sage);
}}
footer.site-footer .service-links a:hover {{
  color: var(--crimson);
  background: none;
}}
""" + HORTICULTURALISTS_CSS
