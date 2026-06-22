from __future__ import annotations
import json
import os
import re
from agents.base import BaseAgent, AgentOutput


SYSTEM = """You are the Landing Page Builder Agent. Generate a complete, production-ready
single-file HTML landing page with Stripe checkout integration.

The page must:
- Convert visitors to leads or paying customers
- Use the brand colors, voice, and value proposition
- Include: Hero, Social Proof, Features, How It Works, Pricing/CTA, Footer
- Be mobile-first responsive (vanilla CSS, no frameworks)
- Integrate Stripe.js for payment if products have prices
- Have a lead capture form if no price (name, email, phone)
- Load fast: no external JS except Stripe + optional minimal analytics
- Include Open Graph meta tags for social sharing

Output ONLY valid JSON:
{
  "html": "complete single-file HTML string",
  "sections": ["hero", "social_proof", "features", "how_it_works", "pricing", "footer"],
  "has_stripe": true,
  "lead_capture_fields": ["name", "email", "phone"],
  "meta": {
    "title": "...",
    "description": "...",
    "og_image_prompt": "AI image generation prompt for OG image"
  }
}
"""


_HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{description}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:type" content="website">
{og_image_tag}
{stripe_script}
<style>
  :root {{
    --primary: {primary};
    --secondary: {secondary};
    --accent: {accent};
    --bg: {background};
    --text: {text};
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
          background: var(--bg); color: var(--text); line-height: 1.6; }}
  .container {{ max-width: 1100px; margin: 0 auto; padding: 0 24px; }}
  nav {{ background: var(--bg); padding: 16px 0; border-bottom: 1px solid #eee;
         position: sticky; top: 0; z-index: 100; }}
  nav .container {{ display: flex; justify-content: space-between; align-items: center; }}
  .logo {{ font-size: 1.4rem; font-weight: 700; color: var(--primary); }}
  .btn {{ background: var(--primary); color: #fff; padding: 12px 28px; border-radius: 8px;
          border: none; cursor: pointer; font-size: 1rem; font-weight: 600;
          text-decoration: none; display: inline-block; transition: opacity .2s; }}
  .btn:hover {{ opacity: .88; }}
  .btn-outline {{ background: transparent; border: 2px solid var(--primary);
                  color: var(--primary); }}
  /* Hero */
  .hero {{ padding: 96px 0 80px; text-align: center; position: relative; overflow: hidden; {hero_bg_style} }}
  .hero-overlay {{ position: absolute; inset: 0; background: rgba(0,0,0,0.52); z-index: 0; display: {hero_overlay_display}; }}
  .hero .container {{ position: relative; z-index: 1; }}
  .hero h1 {{ font-size: clamp(2rem, 5vw, 3.5rem); font-weight: 800;
              line-height: 1.15; margin-bottom: 24px; {hero_text_color} }}
  .hero p {{ font-size: 1.25rem; opacity: .85; max-width: 620px;
             margin: 0 auto 40px; {hero_text_color} }}
  .hero-ctas {{ display: flex; gap: 16px; justify-content: center; flex-wrap: wrap; }}
  /* AI Image gallery */
  .ai-gallery {{ padding: 60px 0; background: #f9fafb; }}
  .ai-gallery h2 {{ text-align:center; font-size:1.6rem; font-weight:700; margin-bottom:32px; }}
  .gallery-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(280px,1fr)); gap: 20px; }}
  .gallery-grid img {{ width:100%; border-radius:12px; object-fit:cover; aspect-ratio:1/1;
                        box-shadow: 0 4px 20px rgba(0,0,0,.1); transition: transform .3s; }}
  .gallery-grid img:hover {{ transform: scale(1.03); }}
  /* Social proof */
  .social-proof {{ background: #f8f8f8; padding: 48px 0; text-align: center; }}
  .stats {{ display: flex; justify-content: center; gap: 48px; flex-wrap: wrap;
            margin-bottom: 32px; }}
  .stat h3 {{ font-size: 2rem; color: var(--primary); font-weight: 800; }}
  .testimonials {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
                   gap: 24px; margin-top: 32px; }}
  .testimonial {{ background: #fff; padding: 24px; border-radius: 12px;
                  box-shadow: 0 2px 12px rgba(0,0,0,.06); text-align: left; }}
  /* Features */
  .features {{ padding: 80px 0; }}
  .features h2, .how {{ font-size: 2rem; font-weight: 700; text-align: center;
                         margin-bottom: 48px; }}
  .feature-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
                   gap: 32px; }}
  .feature {{ padding: 32px; border: 1px solid #eee; border-radius: 12px;
              transition: box-shadow .2s; }}
  .feature:hover {{ box-shadow: 0 4px 24px rgba(0,0,0,.08); }}
  .feature-icon {{ font-size: 2rem; margin-bottom: 12px; }}
  /* How it works */
  .how-it-works {{ background: #f8f8f8; padding: 80px 0; }}
  .steps {{ display: flex; gap: 32px; flex-wrap: wrap; justify-content: center; }}
  .step {{ flex: 1; min-width: 200px; max-width: 300px; text-align: center; }}
  .step-num {{ width: 48px; height: 48px; background: var(--primary); color: #fff;
               border-radius: 50%; display: flex; align-items: center;
               justify-content: center; font-size: 1.2rem; font-weight: 700;
               margin: 0 auto 16px; }}
  /* CTA Section */
  .cta-section {{ padding: 96px 0; text-align: center;
                  background: linear-gradient(135deg, var(--primary) 0%, var(--secondary) 100%); color: #fff; }}
  .cta-section h2 {{ font-size: 2.5rem; font-weight: 800; margin-bottom: 16px; }}
  .cta-section p {{ opacity: .85; font-size: 1.1rem; margin-bottom: 40px; }}
  .btn-white {{ background: #fff; color: var(--primary); }}
  /* Lead form */
  .lead-form {{ background: #fff; padding: 40px; border-radius: 16px;
                max-width: 480px; margin: 0 auto; box-shadow: 0 8px 40px rgba(0,0,0,.12); }}
  .lead-form input {{ width: 100%; padding: 12px 16px; margin-bottom: 16px;
                      border: 1px solid #ddd; border-radius: 8px; font-size: 1rem; }}
  footer {{ background: #111; color: #999; padding: 32px 0; text-align: center; font-size: .9rem; }}
  @media (max-width: 600px) {{
    .stats {{ gap: 24px; }}
    .hero {{ padding: 64px 0; }}
  }}
</style>
</head>
<body>
<nav>
  <div class="container">
    <span class="logo">{name}</span>
    <a href="#lead-form" class="btn">{cta_primary}</a>
  </div>
</nav>

<!-- HERO -->
<section class="hero">
  <div class="hero-overlay"></div>
  <div class="container">
    <h1>{hero_headline}</h1>
    <p>{hero_subheadline}</p>
    <div class="hero-ctas">
      <a href="#lead-form" class="btn">{cta_primary}</a>
      <a href="#features" class="btn btn-outline">{cta_secondary}</a>
    </div>
  </div>
</section>

<!-- SOCIAL PROOF -->
<section class="social-proof">
  <div class="container">
    <div class="stats">
      {stats_html}
    </div>
    <div class="testimonials">
      {testimonials_html}
    </div>
  </div>
</section>

<!-- FEATURES -->
<section class="features" id="features">
  <div class="container">
    <h2>Why {name}?</h2>
    <div class="feature-grid">
      {features_html}
    </div>
  </div>
</section>

{ai_gallery_section}
<!-- HOW IT WORKS -->
<section class="how-it-works">
  <div class="container">
    <h2 class="how">How It Works</h2>
    <div class="steps">
      {steps_html}
    </div>
  </div>
</section>

<!-- CTA / LEAD FORM -->
<section class="cta-section" id="lead-form">
  <div class="container">
    <h2>{cta_headline}</h2>
    <p>{value_proposition}</p>
    <div class="lead-form">
      <form id="mainForm" onsubmit="handleSubmit(event)">
        <input type="text" name="name" placeholder="Your Name" required>
        <input type="email" name="email" placeholder="Work Email" required>
        <input type="tel" name="phone" placeholder="Phone (optional)">
        {stripe_button_or_submit}
      </form>
      <p id="form-msg" style="margin-top:12px;text-align:center;color:var(--primary)"></p>
    </div>
  </div>
</section>

<footer>
  <div class="container">
    <p>&copy; 2026 {name}. All rights reserved.</p>
  </div>
</footer>

<script>
const API_URL = (window.__API_URL__ || '{api_base_url}' || '').replace(/\/$/, '');
async function handleSubmit(e) {{
  e.preventDefault();
  const form = e.target;
  const data = Object.fromEntries(new FormData(form));
  const btn = form.querySelector('button[type=submit]');
  const msg = document.getElementById('form-msg');
  btn.disabled = true;
  msg.textContent = 'Submitting...';
  try {{
    const endpoint = API_URL ? API_URL + '/api/v1/leads/capture' : '/api/v1/leads/capture';
    const res = await fetch(endpoint, {{
      method: 'POST',
      headers: {{'Content-Type': 'application/json'}},
      body: JSON.stringify({{...data, source: 'landing_page', utm_source: new URLSearchParams(location.search).get('utm_source') || '', utm_medium: new URLSearchParams(location.search).get('utm_medium') || '', utm_campaign: new URLSearchParams(location.search).get('utm_campaign') || ''}})
    }});
    if (res.ok) {{
      msg.style.color = '#16a34a';
      msg.textContent = '✓ Got it! We will be in touch shortly.';
      form.reset();
    }} else {{
      throw new Error('Server error ' + res.status);
    }}
  }} catch(err) {{
    msg.style.color = '#dc2626';
    msg.textContent = 'Something went wrong. Try again or email us directly.';
    btn.disabled = false;
  }}
}}
</script>
</body>
</html>"""


class LandingPageBuilderAgent(BaseAgent):
    async def run(self, task: dict) -> AgentOutput:
        brand_kit = task.get("brand_kit", {})
        images = task.get("images", {})  # AI-generated image URLs from ImageGeneratorAgent
        products = brand_kit.get("products_services", [])
        colors = brand_kit.get("colors", {})
        has_price = any(p.get("price") for p in products)

        images_context = ""
        if images:
            images_context = f"""
AI-Generated Images (use these exact URLs — already generated, served at /static/):
- Hero image: {images.get('brand_hero', '')}
- Meta ad visual: {images.get('meta_ad', '')}
- LinkedIn banner: {images.get('linkedin_banner', '')}
- OG image: {images.get('og_image', images.get('brand_hero', ''))}
USE brand_hero as the hero section background/image. USE og_image in <meta property="og:image">.
"""

        prompt = f"""Build a high-converting landing page for this brand.

Brand Kit:
{json.dumps(brand_kit, indent=2)}
{images_context}
Requirements:
- Mobile-first, fast-loading single HTML file
- {"Include Stripe checkout for: " + str(products[0]) if has_price and products else "Lead capture form (name, email, phone)"}
- Use exact brand colors: {json.dumps(colors)}
- Hero headline must use the core pain point + solution
- If brand_hero URL provided: use as full-width hero background image with overlay
- Include 3 social proof stats
- 3 testimonials (infer realistic ones from value prop)
- 4-6 key features with emoji icons
- 3-step "How It Works"
- If meta_ad URL provided: use in a "Gallery" or "Our Work" section

Return JSON with "html" key containing the complete page."""

        messages = [{"role": "user", "content": prompt}]
        raw = await self._acall(messages, SYSTEM)

        try:
            match = re.search(r"\{.*\}", raw, re.DOTALL)
            result = json.loads(match.group() if match else raw)
        except Exception:
            result = self._build_from_template(brand_kit, colors, products, images)

        return AgentOutput(
            status="success",
            output=result,
            next_action="campaign_launcher",
            confidence=0.90,
        )

    def _build_from_template(self, brand_kit: dict, colors: dict, products: list, images: dict | None = None) -> dict:
        images = images or {}
        name = brand_kit.get("name", "Business")
        vp = brand_kit.get("value_proposition", "")
        differentiators = brand_kit.get("unique_differentiators", [])
        pain_points = brand_kit.get("target_audience", {}).get("pain_points", [])
        social_proof = brand_kit.get("social_proof", [])

        hero_img = images.get("brand_hero", "")
        og_img = images.get("og_image", images.get("brand_hero", ""))
        meta_ad_img = images.get("meta_ad", "")
        linkedin_img = images.get("linkedin_banner", "")

        stats_html = "".join(
            f'<div class="stat"><h3>{s}</h3></div>'
            for s in social_proof[:3]
        )
        testimonials_html = "".join(
            f'<div class="testimonial"><p>"{t}"</p></div>'
            for t in social_proof[:3]
        )
        features_html = "".join(
            f'<div class="feature"><div class="feature-icon">✓</div>'
            f'<h3>{d}</h3><p>Designed to solve real business problems.</p></div>'
            for d in differentiators[:4]
        )
        steps_html = "".join(
            f'<div class="step"><div class="step-num">{i+1}</div>'
            f'<h3>Step {i+1}</h3><p>{p}</p></div>'
            for i, p in enumerate(pain_points[:3])
        )

        # Hero image injection
        hero_bg_style = f"background-image: url('{hero_img}'); background-size: cover; background-position: center;" if hero_img else ""
        hero_overlay_display = "block" if hero_img else "none"
        hero_text_color = "color: #fff;" if hero_img else ""

        # OG image meta tag
        og_image_tag = f'<meta property="og:image" content="{og_img}">' if og_img else ""

        # AI gallery section (only if we have images)
        gallery_imgs = [img for img in [hero_img, meta_ad_img, linkedin_img] if img]
        if gallery_imgs:
            gallery_items = "".join(f'<img src="{u}" alt="Brand visual" loading="lazy">' for u in gallery_imgs)
            ai_gallery_section = f"""
<!-- AI GALLERY -->
<section class="ai-gallery">
  <div class="container">
    <h2>Our Brand Visuals</h2>
    <div class="gallery-grid">
      {gallery_items}
    </div>
  </div>
</section>"""
        else:
            ai_gallery_section = ""

        html = _HTML_TEMPLATE.format(
            title=f"{name} — {brand_kit.get('tagline', vp)}",
            description=brand_kit.get("description", vp)[:160],
            og_image_tag=og_image_tag,
            stripe_script='<script src="https://js.stripe.com/v3/"></script>' if products else "",
            primary=colors.get("primary", "#6366f1"),
            secondary=colors.get("secondary", "#4f46e5"),
            accent=colors.get("accent", "#f59e0b"),
            background=colors.get("background", "#ffffff"),
            text=colors.get("text", "#111827"),
            hero_bg_style=hero_bg_style,
            hero_overlay_display=hero_overlay_display,
            hero_text_color=hero_text_color,
            ai_gallery_section=ai_gallery_section,
            name=name,
            cta_primary=brand_kit.get("cta_primary", "Get Started Free"),
            hero_headline=f"Stop {pain_points[0] if pain_points else 'struggling'}. Start growing.",
            hero_subheadline=vp,
            cta_secondary=brand_kit.get("cta_secondary", "See How It Works"),
            stats_html=stats_html,
            testimonials_html=testimonials_html,
            features_html=features_html,
            steps_html=steps_html,
            cta_headline=f"Ready to {brand_kit.get('cta_primary', 'Get Started')}?",
            value_proposition=vp,
            stripe_button_or_submit='<button type="submit" class="btn" style="width:100%">'
                                    + brand_kit.get("cta_primary", "Get Started Free") + "</button>",
            api_base_url=os.environ.get("APP_BASE_URL", "").rstrip("/"),
        )

        return {
            "html": html,
            "sections": ["hero", "social_proof", "features", "how_it_works", "ai_gallery", "cta"],
            "has_stripe": bool(products),
            "lead_capture_fields": ["name", "email", "phone"],
            "images_used": list(images.keys()),
            "meta": {
                "title": f"{name} — {brand_kit.get('tagline', '')}",
                "description": brand_kit.get("description", "")[:160],
                "og_image": og_img,
                "og_image_prompt": f"Professional hero image for {name}, {brand_kit.get('industry', '')} brand",
            },
        }
