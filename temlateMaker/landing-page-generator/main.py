import os
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, colorchooser
from datetime import datetime

APP_DIR = Path(__file__).parent
TEMPLATES_DIR = APP_DIR / "templates"
DEFAULT_OUTPUT_DIR = APP_DIR / "output"


class SafeDict(dict):
    """Return empty string for missing keys to avoid KeyError during format."""
    def __missing__(self, key):
        return ""


def load_template(name: str) -> str:
    path = TEMPLATES_DIR / name
    if not path.exists():
        return f"<!-- Template missing: {name} -->"
    return path.read_text(encoding="utf-8")


def _normalize_color(value: str, fallback: str) -> str:
    v = (value or "").strip()
    if not v:
        return fallback
    if v.startswith("#"):
        return v
    # Simple acceptance of shorthand without '#'
    if len(v) in (3, 6):
        return "#" + v
    return fallback


def build_css(ctx: dict) -> str:
    # Palette defaults
    primary = _normalize_color(ctx.get("primary_color"), "#6366f1")    # indigo-500
    secondary = _normalize_color(ctx.get("secondary_color"), "#22c55e")  # green-500
    accent = _normalize_color(ctx.get("accent_color"), "#f59e0b")      # amber-500
    bg = _normalize_color(ctx.get("bg_color"), "#ffffff")
    surface = _normalize_color(ctx.get("surface_color"), "#ffffff")
    text = _normalize_color(ctx.get("text_color"), "#111827")          # gray-900
    muted = _normalize_color(ctx.get("muted_color"), "#6b7280")        # gray-500

    # Advanced CSS options
    hover_intensity = (ctx.get("hover_intensity") or "subtle").lower()  # none|subtle|strong
    radius_key = (ctx.get("radius") or "md").lower()                    # sm|md|lg
    transition_key = (ctx.get("transition") or "normal").lower()        # fast|normal|slow

    hover_translate = {
        "none": "0px",
        "subtle": "-1px",
        "strong": "-3px",
    }.get(hover_intensity, "-1px")

    hover_shadow = {
        "none": "0 0 0 rgba(0,0,0,0)",
        "subtle": "0 8px 24px rgba(0,0,0,0.08)",
        "strong": "0 16px 40px rgba(0,0,0,0.15)",
    }.get(hover_intensity, "0 8px 24px rgba(0,0,0,0.08)")

    radius_value = {
        "sm": "8px",
        "md": "12px",
        "lg": "20px",
    }.get(radius_key, "12px")

    transition_value = {
        "fast": ".12s",
        "normal": ".2s",
        "slow": ".32s",
    }.get(transition_key, ".2s")

    return f""":root {{
  --primary: {primary};
  --secondary: {secondary};
  --accent: {accent};
  --text: {text};
  --muted: {muted};
  --bg: {bg};
  --surface: {surface};
  --border: #e5e7eb;
  --radius: {radius_value};
  --hover-translate: {hover_translate};
  --hover-shadow: {hover_shadow};
  --transition: {transition_value};

  /* spacing + container */
  --space-1: .25rem;
  --space-2: .5rem;
  --space-3: .75rem;
  --space-4: 1rem;
  --space-5: 1.25rem;
  --space-6: 1.5rem;
  --container-max: 1200px;
}}

/* Reset & base */
*, *::before, *::after {{ box-sizing: border-box; }}
html {{ -webkit-text-size-adjust: 100%; }}
body {{
  margin: 0;
  font-family: ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, "Apple Color Emoji", "Segoe UI Emoji";
  color: var(--text);
  background: var(--bg);
  line-height: 1.65;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}}

img, svg {{ display: block; max-width: 100%; height: auto; }}

/* Typography */
h1 {{ font-size: clamp(2rem, 5vw, 3.2rem); line-height: 1.15; margin: 0 0 .6rem; letter-spacing: -0.02em; }}
h2 {{ font-size: clamp(1.6rem, 3.5vw, 2.2rem); line-height: 1.2; margin: 0 0 .75rem; letter-spacing: -0.01em; }}
h3 {{ font-size: clamp(1.15rem, 2vw, 1.35rem); line-height: 1.3; margin: .5rem 0; }}
p {{ margin: 0 0 1rem; color: var(--muted); }}

/* Links & buttons */
a {{ color: var(--primary); text-decoration: none; }}
a:hover {{ color: var(--accent); }}
:focus-visible {{ outline: 3px solid var(--primary); outline-offset: 3px; border-radius: 6px; }}

.btn {{
  display: inline-block;
  padding: .8rem 1.25rem;
  border-radius: 12px;
  font-weight: 700;
  background: var(--primary);
  color: #fff;
  border: 1px solid transparent;
  transition: transform var(--transition) ease, box-shadow var(--transition) ease, background var(--transition) ease, color var(--transition) ease;
  will-change: transform, box-shadow;
}}
.btn:hover {{ transform: translateY(var(--hover-translate)); box-shadow: var(--hover-shadow); }}
.btn:active {{ transform: translateY(0); filter: brightness(.98); }}
.btn-outline {{ background: transparent; color: var(--primary); border-color: var(--primary); }}
.btn-outline:hover {{ background: color-mix(in srgb, var(--primary) 10%, transparent); }}
.btn-secondary {{ background: var(--secondary); }}

.container {{
  max-width: min(var(--container-max), 92vw);
  margin: 0 auto;
  padding-inline: clamp(16px, 3vw, 32px);
}}
section {{ padding-block: clamp(2rem, 6vw, 5rem); }}

/* Navbar */
.navbar {{
  position: sticky; top: 0; z-index: 20;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-block: 14px;
  background: color-mix(in srgb, var(--bg) 92%, transparent);
  backdrop-filter: saturate(140%) blur(6px);
  border-bottom: 1px solid var(--border);
}}
.navbar .brand {{ font-weight: 800; font-size: 1.06rem; display: inline-flex; gap: 10px; align-items: center; color: var(--text); }}
.navbar nav {{ display: inline-flex; align-items: center; flex-wrap: wrap; gap: 6px; }}
.navbar nav a {{ color: var(--muted); padding: 8px 10px; border-radius: 10px; }}
.navbar nav a:hover, .navbar nav a:focus-visible {{ background: color-mix(in srgb, var(--primary) 10%, transparent); color: var(--text); }}

@media (max-width: 640px) {{
  .navbar {{ gap: 10px; }}
  .navbar nav a {{ padding: 6px 8px; }}
}}

/* Hero */
.hero {{
  padding: clamp(3rem, 8vw, 6rem) 0;
  background-size: cover;
  background-position: center;
  text-align: center;
  position: relative;
  isolation: isolate;
}}
.hero::before {{
  content: "";
  position: absolute; inset: 0; z-index: -1;
  background: linear-gradient(180deg, color-mix(in srgb, var(--bg) 70%, transparent), transparent 40%, color-mix(in srgb, var(--bg) 85%, transparent));
}}
.hero h1 {{ margin: 0 0 12px; }}
.hero p {{ color: var(--muted); max-width: 760px; margin: 0 auto 24px; }}

/* Grid utilities */
.grid {{ display: grid; gap: clamp(16px, 3vw, 24px); }}
.grid-3 {{ grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); }}
.grid-4 {{ grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); }}

/* Cards */
.card {{
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: clamp(16px, 2.5vw, 24px);
  background: var(--surface);
  box-shadow: 0 1px 2px rgba(0,0,0,0.05);
  transition: transform var(--transition) ease, box-shadow var(--transition) ease, border-color var(--transition) ease;
}}
.card:hover {{ transform: translateY(var(--hover-translate)); box-shadow: var(--hover-shadow); border-color: color-mix(in srgb, var(--primary) 20%, var(--border)); }}
.card h3 {{ margin-top: 0; color: var(--text); }}

/* Pricing helpers */
.price {{ font-size: clamp(1.4rem, 4vw, 2rem); font-weight: 800; color: var(--text); margin-bottom: .25rem; }}

/* Forms */
.contact-form {{
  max-width: 760px;
  margin: 0 auto;
  display: grid;
  gap: 14px;
}}
.input, input[type="text"], input[type="email"], textarea, select {{
  width: 100%;
  padding: 12px 14px;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: #fff;
  color: var(--text);
  outline: none;
  transition: border-color var(--transition) ease, box-shadow var(--transition) ease;
}}
.input:focus, input[type="text"]:focus, input[type="email"]:focus, textarea:focus, select:focus {{
  border-color: color-mix(in srgb, var(--primary) 60%, var(--border));
  box-shadow: 0 0 0 4px color-mix(in srgb, var(--primary) 18%, transparent);
}}
textarea {{ min-height: 120px; resize: vertical; }}
label {{ font-weight: 600; color: var(--text); }}

/* Footer */
.footer {{
  margin-top: 40px;
  padding: 24px 0;
  border-top: 1px solid var(--border);
  color: var(--muted);
  text-align: center;
}}

/* Accessibility helpers */
.sr-only {{
  position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip: rect(0,0,0,0); border: 0;
}}

/* Motion preferences */
@media (prefers-reduced-motion: reduce) {{
  * {{ transition: none !important; animation: none !important; }}
}}

/* Dark mode (auto) */
@media (prefers-color-scheme: dark) {{
  :root {{
    --bg: #0b0f17;
    --surface: #111827;
    --text: #f3f4f6;
    --muted: #9ca3af;
    --border: #1f2937;
  }}
  .navbar {{ background: color-mix(in srgb, var(--bg) 90%, transparent); }}
  .btn-outline {{ color: var(--primary); border-color: color-mix(in srgb, var(--primary) 70%, var(--border)); }}
  .input, input[type="text"], input[type="email"], textarea, select {{ background: #0e1623; border-color: var(--border); color: var(--text); }}
  .card {{ background: #0e1623; border-color: var(--border); box-shadow: 0 1px 2px rgba(0,0,0,.4); }}
}}
"""


def build_html(content: str, title: str, include_bootstrap: bool) -> str:
    bootstrap_head = """
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet" integrity="sha384-QWTKZyjpPEjISv5WaRU9OFeRpok6YctnYmDr5pNlyT2bRjXh0JMhjY6hW+ALEwIH" crossorigin="anonymous">
    """ if include_bootstrap else ""

    bootstrap_js = """
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js" integrity="sha384-YvpcrYf0tY3lHB60NNkmXc5s9fDVZLESaAA55NDzOxhy9GkcIdslK1eN7N6jIeHz" crossorigin="anonymous"></script>
    """ if include_bootstrap else ""

    return f"""<!DOCTYPE html>
<html lang=\"fr\">
<head>
  <meta charset=\"utf-8\" />
  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />
  <title>{title or 'Landing Page'}</title>
  {bootstrap_head}
  <link rel=\"stylesheet\" href=\"style.css\" />
</head>
<body>
  {content}
  {bootstrap_js}
</body>
</html>
"""


def generate_site(ctx: dict, selected: list[str], out_dir: Path, include_bootstrap: bool) -> None:
    order = [
        ("navbar", "navbar.html"),
        ("hero", "hero.html"),
        ("services", "services.html"),
        ("cards", "cards.html"),
        ("testimonials", "testimonials.html"),
        ("pricing", "pricing.html"),
        ("form", "form.html"),
        ("footer", "footer.html"),
    ]

    # Default data to enrich templates
    defaults = {
        "year": str(datetime.now().year),
        "brand": ctx.get("site_title") or "Ma Marque",
        "cta_text": ctx.get("cta_text") or "Contactez-nous",
        "cta_link": ctx.get("cta_link") or "#",
        # Services defaults
        "service1_title": "Service A", "service1_text": "Description brève du service A.",
        "service2_title": "Service B", "service2_text": "Description brève du service B.",
        "service3_title": "Service C", "service3_text": "Description brève du service C.",
        # Testimonials defaults
        "testi1_name": "Alice", "testi1_quote": "Excellent service !",
        "testi2_name": "Bob",   "testi2_quote": "Rapide et efficace.",
        "testi3_name": "Chloé", "testi3_quote": "Je recommande vivement.",
        # Pricing defaults
        "price1_title": "Starter", "price1_price": "9€",  "price1_feat": "1 projet, Support email",
        "price2_title": "Pro",     "price2_price": "29€", "price2_feat": "5 projets, Support prioritaire",
        "price3_title": "Business", "price3_price": "99€", "price3_feat": "Illimité, Success manager",
        # Cards defaults (4)
        "cards_title": "Nos cartes",
        "card1_title": "Carte 1", "card1_text": "Texte de carte 1.",
        "card2_title": "Carte 2", "card2_text": "Texte de carte 2.",
        "card3_title": "Carte 3", "card3_text": "Texte de carte 3.",
        "card4_title": "Carte 4", "card4_text": "Texte de carte 4.",
        # Form defaults
        "form_title": "Contactez-nous",
        "form_action": "#",
        "form_submit_text": "Envoyer",
        "form_placeholder_name": "Votre nom",
        "form_placeholder_email": "Votre email",
        "form_placeholder_message": "Votre message",
    }

    data = SafeDict({**defaults, **ctx})

    # Computed fields for conditional rendering in templates
    logo_path = str(data.get("logo_path", "")).strip()
    data["logo_img"] = f'<img src="{logo_path}" alt="Logo" height="28">' if logo_path else ""

    hero_image_path = str(data.get("hero_image_path", "")).strip()
    data["hero_bg_style"] = f" style=\"background-image:url('{hero_image_path}')\"" if hero_image_path else ""

    parts: list[str] = []
    for key, filename in order:
        if key in selected:
            tpl = load_template(filename)
            parts.append(tpl.format_map(data))

    html = build_html("\n".join(parts), ctx.get("site_title", ""), include_bootstrap)

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(html, encoding="utf-8")
    # Pass whole ctx so the palette and advanced options are used
    (out_dir / "style.css").write_text(build_css(ctx), encoding="utf-8")


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Générateur de Landing Page")
        self.geometry("980x980")

        self.include_bootstrap = tk.BooleanVar(value=True)

        # Palette de couleurs (variables CSS)
        self.primary_color = tk.StringVar(value="#6366f1")
        self.secondary_color = tk.StringVar(value="#22c55e")
        self.accent_color = tk.StringVar(value="#f59e0b")
        self.bg_color = tk.StringVar(value="#ffffff")
        self.surface_color = tk.StringVar(value="#ffffff")
        self.text_color = tk.StringVar(value="#111827")
        self.muted_color = tk.StringVar(value="#6b7280")

        # Advanced CSS options (labels in FR mapped to keys)
        self.hover_choice = tk.StringVar(value="Léger")     # -> subtle
        self.radius_choice = tk.StringVar(value="Moyen")     # -> md
        self.transition_choice = tk.StringVar(value="Normal")# -> normal

        self.HOVER_MAP = {"Aucun": "none", "Léger": "subtle", "Prononcé": "strong"}
        self.RADIUS_MAP = {"Petit": "sm", "Moyen": "md", "Grand": "lg"}
        self.SPEED_MAP = {"Rapide": "fast", "Normal": "normal", "Lent": "slow"}

        # Component selections
        self.sel_navbar = tk.BooleanVar(value=True)
        self.sel_hero = tk.BooleanVar(value=True)
        self.sel_services = tk.BooleanVar(value=True)
        self.sel_cards = tk.BooleanVar(value=False)
        self.sel_testimonials = tk.BooleanVar(value=False)
        self.sel_pricing = tk.BooleanVar(value=False)
        self.sel_form = tk.BooleanVar(value=False)
        self.sel_footer = tk.BooleanVar(value=True)

        # Content variables
        self.site_title = tk.StringVar(value="NeoSafi – Votre partenaire digital")
        self.site_paragraph = tk.StringVar(value="Nous aidons les TPE/PME à réussir leur transformation numérique.")
        self.logo_path = tk.StringVar(value="")
        self.hero_image_path = tk.StringVar(value="")
        self.cta_text = tk.StringVar(value="Commencer")
        self.cta_link = tk.StringVar(value="#")

        # Cards content (4)
        self.cards_title = tk.StringVar(value="Nos cartes")
        self.card1_title = tk.StringVar(value="Carte 1")
        self.card1_text = tk.StringVar(value="Texte de carte 1.")
        self.card2_title = tk.StringVar(value="Carte 2")
        self.card2_text = tk.StringVar(value="Texte de carte 2.")
        self.card3_title = tk.StringVar(value="Carte 3")
        self.card3_text = tk.StringVar(value="Texte de carte 3.")
        self.card4_title = tk.StringVar(value="Carte 4")
        self.card4_text = tk.StringVar(value="Texte de carte 4.")

        # Form content
        self.form_title = tk.StringVar(value="Contactez-nous")
        self.form_action = tk.StringVar(value="#")
        self.form_submit_text = tk.StringVar(value="Envoyer")

        self._build_ui()

    def _build_ui(self) -> None:
        # Scrollable container
        container = ttk.Frame(self)
        container.pack(fill=tk.BOTH, expand=True)

        canvas = tk.Canvas(container, highlightthickness=0)
        vbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vbar.set)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vbar.pack(side=tk.RIGHT, fill=tk.Y)

        root = ttk.Frame(canvas)
        root_id = canvas.create_window((0, 0), window=root, anchor="nw")

        def _on_frame_configure(event):
            # Update scrollregion to match frame size
            canvas.configure(scrollregion=canvas.bbox("all"))

        def _on_canvas_configure(event):
            # Make the inner frame width track the canvas width
            canvas.itemconfigure(root_id, width=event.width)

        root.bind("<Configure>", _on_frame_configure)
        canvas.bind("<Configure>", _on_canvas_configure)

        # Mouse wheel scrolling (Windows/macOS)
        def _on_mousewheel(event):
            delta = event.delta
            if os.name == "nt":
                canvas.yview_scroll(-int(delta/120), "units")
            else:
                canvas.yview_scroll(-int(delta), "units")

        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        # Linux (some environments)
        canvas.bind_all("<Button-4>", lambda e: canvas.yview_scroll(-1, "units"))
        canvas.bind_all("<Button-5>", lambda e: canvas.yview_scroll(1, "units"))

        # Settings
        settings = ttk.LabelFrame(root, text="Paramètres & Contenus")
        settings.pack(fill=tk.X, padx=4, pady=4)

        # Row 0: Title
        ttk.Label(settings, text="Titre du site").grid(row=0, column=0, sticky=tk.W, padx=6, pady=6)
        ttk.Entry(settings, textvariable=self.site_title, width=50).grid(row=0, column=1, sticky=tk.W, padx=6, pady=6)

        # Row 1: Paragraph
        ttk.Label(settings, text="Paragraphe").grid(row=1, column=0, sticky=tk.W, padx=6, pady=6)
        ttk.Entry(settings, textvariable=self.site_paragraph, width=70).grid(row=1, column=1, sticky=tk.W, padx=6, pady=6)

        # Row 2: Bootstrap only (la palette arrive plus bas)
        ttk.Checkbutton(settings, text="Inclure Bootstrap (CDN)", variable=self.include_bootstrap).grid(row=2, column=0, sticky=tk.W, padx=6)

        # Row 3: Assets
        ttk.Label(settings, text="Logo (optionnel)").grid(row=3, column=0, sticky=tk.W, padx=6, pady=6)
        self._file_row(settings, self.logo_path).grid(row=3, column=1, sticky=tk.W, padx=6, pady=6)

        ttk.Label(settings, text="Image Hero (optionnel)").grid(row=4, column=0, sticky=tk.W, padx=6, pady=6)
        self._file_row(settings, self.hero_image_path).grid(row=4, column=1, sticky=tk.W, padx=6, pady=6)

        # Row 5: CTA
        ttk.Label(settings, text="Texte CTA").grid(row=5, column=0, sticky=tk.W, padx=6, pady=6)
        ttk.Entry(settings, textvariable=self.cta_text, width=30).grid(row=5, column=1, sticky=tk.W, padx=6, pady=6)
        ttk.Label(settings, text="Lien CTA").grid(row=5, column=2, sticky=tk.W, padx=6, pady=6)
        ttk.Entry(settings, textvariable=self.cta_link, width=30).grid(row=5, column=3, sticky=tk.W, padx=6, pady=6)

        # Row 6: Palette de couleurs
        palette = ttk.LabelFrame(settings, text="Palette de couleurs")
        palette.grid(row=6, column=0, columnspan=4, sticky=tk.EW, padx=6, pady=8)

        self._color_row(palette, "Primaire", self.primary_color, 0)
        self._color_row(palette, "Secondaire", self.secondary_color, 1)
        self._color_row(palette, "Accent", self.accent_color, 2)
        self._color_row(palette, "Fond (bg)", self.bg_color, 3)
        self._color_row(palette, "Surface (cartes)", self.surface_color, 4)
        self._color_row(palette, "Texte", self.text_color, 5)
        self._color_row(palette, "Muted", self.muted_color, 6)

        # Row 7: Styles avancés
        styles = ttk.LabelFrame(settings, text="Styles avancés (CSS)")
        styles.grid(row=7, column=0, columnspan=4, sticky=tk.EW, padx=6, pady=8)
        ttk.Label(styles, text="Hover animation").grid(row=0, column=0, sticky=tk.W, padx=6, pady=6)
        hover_cb = ttk.Combobox(styles, textvariable=self.hover_choice, state="readonly", values=["Aucun", "Léger", "Prononcé"], width=12)
        hover_cb.grid(row=0, column=1, sticky=tk.W, padx=6, pady=6)

        ttk.Label(styles, text="Arrondi (radius)").grid(row=0, column=2, sticky=tk.W, padx=6, pady=6)
        radius_cb = ttk.Combobox(styles, textvariable=self.radius_choice, state="readonly", values=["Petit", "Moyen", "Grand"], width=12)
        radius_cb.grid(row=0, column=3, sticky=tk.W, padx=6, pady=6)

        ttk.Label(styles, text="Vitesse des transitions").grid(row=0, column=4, sticky=tk.W, padx=6, pady=6)
        speed_cb = ttk.Combobox(styles, textvariable=self.transition_choice, state="readonly", values=["Rapide", "Normal", "Lent"], width=12)
        speed_cb.grid(row=0, column=5, sticky=tk.W, padx=6, pady=6)

        for i in range(6):
            settings.grid_columnconfigure(i, weight=1)

        # Components selection
        comp = ttk.LabelFrame(root, text="Composants à inclure")
        comp.pack(fill=tk.X, padx=4, pady=4)
        ttk.Checkbutton(comp, text="Navbar", variable=self.sel_navbar).grid(row=0, column=0, sticky=tk.W, padx=6, pady=6)
        ttk.Checkbutton(comp, text="Hero", variable=self.sel_hero).grid(row=0, column=1, sticky=tk.W, padx=6, pady=6)
        ttk.Checkbutton(comp, text="Services", variable=self.sel_services).grid(row=0, column=2, sticky=tk.W, padx=6, pady=6)
        ttk.Checkbutton(comp, text="Cartes (groupe)", variable=self.sel_cards).grid(row=0, column=3, sticky=tk.W, padx=6, pady=6)
        ttk.Checkbutton(comp, text="Témoignages", variable=self.sel_testimonials).grid(row=0, column=4, sticky=tk.W, padx=6, pady=6)
        ttk.Checkbutton(comp, text="Pricing", variable=self.sel_pricing).grid(row=0, column=5, sticky=tk.W, padx=6, pady=6)
        ttk.Checkbutton(comp, text="Formulaire", variable=self.sel_form).grid(row=0, column=6, sticky=tk.W, padx=6, pady=6)
        ttk.Checkbutton(comp, text="Footer", variable=self.sel_footer).grid(row=0, column=7, sticky=tk.W, padx=6, pady=6)

        # Extra contents for Cards + Form
        extra = ttk.LabelFrame(root, text="Contenus supplémentaires")
        extra.pack(fill=tk.X, padx=4, pady=4)

        # Cards fields (one row)
        ttk.Label(extra, text="Titre cartes").grid(row=0, column=0, sticky=tk.W, padx=6, pady=6)
        ttk.Entry(extra, textvariable=self.cards_title, width=30).grid(row=0, column=1, sticky=tk.W, padx=6, pady=6)
        ttk.Label(extra, text="Carte1 titre").grid(row=0, column=2, sticky=tk.W, padx=6, pady=6)
        ttk.Entry(extra, textvariable=self.card1_title, width=22).grid(row=0, column=3, sticky=tk.W, padx=6, pady=6)
        ttk.Label(extra, text="Carte1 texte").grid(row=0, column=4, sticky=tk.W, padx=6, pady=6)
        ttk.Entry(extra, textvariable=self.card1_text, width=30).grid(row=0, column=5, sticky=tk.W, padx=6, pady=6)

        ttk.Label(extra, text="Carte2 titre").grid(row=1, column=0, sticky=tk.W, padx=6, pady=6)
        ttk.Entry(extra, textvariable=self.card2_title, width=22).grid(row=1, column=1, sticky=tk.W, padx=6, pady=6)
        ttk.Label(extra, text="Carte2 texte").grid(row=1, column=2, sticky=tk.W, padx=6, pady=6)
        ttk.Entry(extra, textvariable=self.card2_text, width=30).grid(row=1, column=3, sticky=tk.W, padx=6, pady=6)

        ttk.Label(extra, text="Carte3 titre").grid(row=1, column=4, sticky=tk.W, padx=6, pady=6)
        ttk.Entry(extra, textvariable=self.card3_title, width=22).grid(row=1, column=5, sticky=tk.W, padx=6, pady=6)
        ttk.Label(extra, text="Carte3 texte").grid(row=1, column=6, sticky=tk.W, padx=6, pady=6)
        ttk.Entry(extra, textvariable=self.card3_text, width=30).grid(row=1, column=7, sticky=tk.W, padx=6, pady=6)

        ttk.Label(extra, text="Carte4 titre").grid(row=2, column=0, sticky=tk.W, padx=6, pady=6)
        ttk.Entry(extra, textvariable=self.card4_title, width=22).grid(row=2, column=1, sticky=tk.W, padx=6, pady=6)
        ttk.Label(extra, text="Carte4 texte").grid(row=2, column=2, sticky=tk.W, padx=6, pady=6)
        ttk.Entry(extra, textvariable=self.card4_text, width=30).grid(row=2, column=3, sticky=tk.W, padx=6, pady=6)

        # Form fields
        ttk.Label(extra, text="Titre formulaire").grid(row=3, column=0, sticky=tk.W, padx=6, pady=6)
        ttk.Entry(extra, textvariable=self.form_title, width=30).grid(row=3, column=1, sticky=tk.W, padx=6, pady=6)
        ttk.Label(extra, text="Action (URL)").grid(row=3, column=2, sticky=tk.W, padx=6, pady=6)
        ttk.Entry(extra, textvariable=self.form_action, width=30).grid(row=3, column=3, sticky=tk.W, padx=6, pady=6)
        ttk.Label(extra, text="Texte bouton").grid(row=3, column=4, sticky=tk.W, padx=6, pady=6)
        ttk.Entry(extra, textvariable=self.form_submit_text, width=20).grid(row=3, column=5, sticky=tk.W, padx=6, pady=6)

        # Actions
        actions = ttk.Frame(root)
        actions.pack(fill=tk.X, pady=10)
        ttk.Button(actions, text="Générer mon site", command=self.on_generate).pack(side=tk.LEFT)
        self.status = ttk.Label(actions, text="Prêt.")
        self.status.pack(side=tk.LEFT, padx=10)

    def _file_row(self, parent: ttk.Frame, var: tk.StringVar) -> ttk.Frame:
        frame = ttk.Frame(parent)
        entry = ttk.Entry(frame, textvariable=var, width=50)
        entry.pack(side=tk.LEFT)
        def browse():
            path = filedialog.askopenfilename(title="Choisir un fichier", filetypes=[("Images", "*.png;*.jpg;*.jpeg;*.gif;*.svg"), ("Tous les fichiers", "*.*")])
            if path:
                var.set(path)
        ttk.Button(frame, text="Parcourir…", command=browse).pack(side=tk.LEFT, padx=6)
        return frame

    def _color_row(self, parent: ttk.Frame, label: str, var: tk.StringVar, row: int) -> None:
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky=tk.W, padx=6, pady=4)
        entry = ttk.Entry(parent, textvariable=var, width=15)
        entry.grid(row=row, column=1, sticky=tk.W, padx=6, pady=4)
        ttk.Button(parent, text="Choisir…", command=lambda v=var: self._pick_color_for(v)).grid(row=row, column=2, sticky=tk.W, padx=6, pady=4)

    def _pick_color_for(self, var: tk.StringVar):
        color_tuple = colorchooser.askcolor(color=var.get())
        if color_tuple and color_tuple[1]:
            var.set(color_tuple[1])

    # Backward compatibility (not used directly now)
    def _pick_color(self):
        self._pick_color_for(self.primary_color)

    def on_generate(self):
        try:
            selected = []
            if self.sel_navbar.get():
                selected.append("navbar")
            if self.sel_hero.get():
                selected.append("hero")
            if self.sel_services.get():
                selected.append("services")
            if self.sel_cards.get():
                selected.append("cards")
            if self.sel_testimonials.get():
                selected.append("testimonials")
            if self.sel_pricing.get():
                selected.append("pricing")
            if self.sel_form.get():
                selected.append("form")
            if self.sel_footer.get():
                selected.append("footer")

            # Map FR labels to internal keys
            hover_intensity = self.HOVER_MAP.get(self.hover_choice.get(), "subtle")
            radius = self.RADIUS_MAP.get(self.radius_choice.get(), "md")
            transition = self.SPEED_MAP.get(self.transition_choice.get(), "normal")

            ctx = {
                "site_title": self.site_title.get().strip(),
                "site_paragraph": self.site_paragraph.get().strip(),
                # colors
                "primary_color": self.primary_color.get().strip(),
                "secondary_color": self.secondary_color.get().strip(),
                "accent_color": self.accent_color.get().strip(),
                "bg_color": self.bg_color.get().strip(),
                "surface_color": self.surface_color.get().strip(),
                "text_color": self.text_color.get().strip(),
                "muted_color": self.muted_color.get().strip(),
                # assets
                "logo_path": self.logo_path.get().strip(),
                "hero_image_path": self.hero_image_path.get().strip(),
                # cta
                "cta_text": self.cta_text.get().strip(),
                "cta_link": self.cta_link.get().strip(),
                # advanced css
                "hover_intensity": hover_intensity,
                "radius": radius,
                "transition": transition,
                # cards content
                "cards_title": self.cards_title.get().strip(),
                "card1_title": self.card1_title.get().strip(),
                "card1_text": self.card1_text.get().strip(),
                "card2_title": self.card2_title.get().strip(),
                "card2_text": self.card2_text.get().strip(),
                "card3_title": self.card3_title.get().strip(),
                "card3_text": self.card3_text.get().strip(),
                "card4_title": self.card4_title.get().strip(),
                "card4_text": self.card4_text.get().strip(),
                # form content
                "form_title": self.form_title.get().strip(),
                "form_action": self.form_action.get().strip(),
                "form_submit_text": self.form_submit_text.get().strip(),
                "form_placeholder_name": "Votre nom",
                "form_placeholder_email": "Votre email",
                "form_placeholder_message": "Votre message",
            }

            out_dir = filedialog.askdirectory(title="Choisir le dossier de sortie", initialdir=str(DEFAULT_OUTPUT_DIR))
            if not out_dir:
                out_dir = str(DEFAULT_OUTPUT_DIR)

            generate_site(ctx, selected, Path(out_dir), include_bootstrap=self.include_bootstrap.get())
            self.status.config(text=f"Fichiers générés dans: {out_dir}")
            messagebox.showinfo("Succès", f"Site généré dans:\n{out_dir}")
        except Exception as e:
            messagebox.showerror("Erreur", str(e))


if __name__ == "__main__":
    App().mainloop()