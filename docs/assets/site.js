const enhancePage = () => {
  const title = document.querySelector(".md-header__topic:first-child .md-ellipsis");
  const logo = document.querySelector('[data-md-component="logo"]');
  if (title && logo && !title.closest("a")) {
    const link = document.createElement("a");
    link.className = "pysely-home-link";
    link.href = logo.href;
    title.replaceWith(link);
    link.append(title);
  }

  const slugs = new Set();
  const slugify = value => value
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "");

  for (const set of document.querySelectorAll(".tabbed-set")) {
    const labels = set.querySelectorAll(":scope > .tabbed-labels > label");
    const block = set.parentElement?.closest(".tabbed-block");
    const outerSet = block?.parentElement?.closest(".tabbed-set");
    let prefix = "";

    if (block && outerSet) {
      const blocks = [...block.parentElement.children].filter(child =>
        child.classList.contains("tabbed-block")
      );
      const outerLabels = outerSet.querySelectorAll(":scope > .tabbed-labels > label");
      prefix = slugify(outerLabels[blocks.indexOf(block)]?.textContent || "");
    }

    for (const label of labels) {
      const input = document.getElementById(label.htmlFor);
      if (!input) continue;

      const base = [prefix, slugify(label.textContent || "")].filter(Boolean).join("-");
      let slug = base;
      let suffix = 2;
      while (slugs.has(slug)) slug = `${base}-${suffix++}`;
      slugs.add(slug);

      input.id = slug;
      label.htmlFor = slug;
    }
  }

  const selected = document.getElementById(location.hash.slice(1));
  if (selected?.matches('.tabbed-set > input[type="radio"]')) selected.click();
};

document.addEventListener("click", event => {
  if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  if (!(event.target instanceof Element)) return;
  const link = event.target.closest("a[href]");
  if (!link || link.target || link.hasAttribute("download")) return;

  const destination = new URL(link.href, location.href);
  if (destination.origin !== location.origin) return;
  const opensPlayground = destination.pathname.endsWith("/playground/");
  const leavesPlayground = document.querySelector("#playground-workbench")
    && link.matches('[data-md-component="logo"], .pysely-home-link');
  if (!opensPlayground && !leavesPlayground) return;

  event.preventDefault();
  event.stopImmediatePropagation();
  location.assign(destination.href);
}, true);

if (typeof document$ !== "undefined") document$.subscribe(enhancePage);
else enhancePage();

// Keep the homepage lightweight until a visitor asks for the real editor.
function mountPreview() {
  const home = document.querySelector(".py-home");
  if (!home || home.dataset.ready) return;
  home.dataset.ready = "true";
  const examples = {
    select: ['db.select_from("person")\n.select("id")\n.select("first_name")\n.where("status", "=", "active")',
      'select "id", "first_name"\nfrom "person"\nwhere "status" = $1', 'id: int · first_name: str'],
    join: ['db.select_from("person")\n.left_join("pet", "owner_id", "person.id")\n.select("person.id")\n.select_as("pet.name", "pet_name")',
      'select "person"."id", "pet"."name" as "pet_name"\nfrom "person"\nleft join "pet" on "owner_id" = "person"."id"', 'id: int · pet_name: str | None'],
    aggregate: ['db.select_from("pet")\n.select("owner_id")\n.aggregate("count", "*", "pets")\n.group_by("owner_id")',
      'select "owner_id", count(*) as "pets"\nfrom "pet"\ngroup by "owner_id"', 'owner_id: int · pets: int'],
    error: ['db.select_from("person")\n.select("id")\n.where("status", "=", "paused")',
      'select "id"\nfrom "person"\nwhere "status" = $1', 'Type error · status accepts "active" or "inactive".'],
  };
  const highlight = (element, text) => {
    element.replaceChildren();
    for (const part of text.split(/("[^"]*"|\b(?:select|from|where|as|left join|group by|on|count|aggregate|select_as|select_from|left_join|group_by)\b)/g)) {
      if (!part) continue;
      const token = document.createElement(part.startsWith('"') ? "span" : "strong");
      token.textContent = part;
      element.append(token);
    }
  };
  const buttons = home.querySelectorAll("[data-sample]");
  const choose = key => {
    const [python, sql, hint] = examples[key];
    highlight(home.querySelector("#py-python"), "query = (\n    " + python.replaceAll("\n", "\n    ") + "\n)");
    highlight(home.querySelector("#py-sql"), sql);
    home.querySelector(".py-hint code").textContent = hint;
    home.querySelector(".py-hint").dataset.error = key === "error";
    home.querySelector(".py-choices a").href = "playground/?example=" + (key === "join" ? "nullable" : key);
    for (const button of buttons) button.setAttribute("aria-pressed", String(button.dataset.sample === key));
  };
  for (const button of buttons) button.onclick = () => choose(button.dataset.sample);
  choose("select");
  const demo = home.querySelector("#py-demo");
  const live = home.querySelector("#py-live");
  demo.onclick = () => {
    live.hidden = !live.hidden;
    live.replaceChildren();
    demo.textContent = live.hidden ? "▶ See autocomplete" : "Close demo";
    if (!live.hidden) {
      const frame = document.createElement("iframe");
      frame.title = "Live Python autocomplete";
      frame.src = "playground/?demo=1";
      live.append(frame);
      live.scrollIntoView({block:"nearest"});
    }
  };
}
if (typeof document$ !== "undefined") document$.subscribe(mountPreview);
else mountPreview();
