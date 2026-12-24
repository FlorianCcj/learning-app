// À exécuter dans la page (outil JavaScript du navigateur). Ne modifie rien.
(() => {
  const visible = (e) => e.getClientRects().length > 0 && getComputedStyle(e).visibility !== "hidden";
  const decrit = (e) => `${e.tagName.toLowerCase()} « ${(e.innerText || e.getAttribute("aria-label") || "").trim().slice(0, 40)} »`;
  const actions = [...document.querySelectorAll("a[href], button, input, select, textarea, [role=button], [role=switch], [role=tab]")].filter(visible);
  const nom = (e) => e.getAttribute("aria-label") || e.getAttribute("aria-labelledby") || e.labels?.[0]?.innerText || e.innerText?.trim() || e.title;
  const niveaux = [...document.querySelectorAll("h1, h2, h3, h4, h5, h6")].filter(visible).map((h) => +h.tagName[1]);
  // Un lien dans une phrase est exempté de la taille minimale.
  const tropPetit = (e) => { const r = e.getBoundingClientRect(); return (r.width < 44 || r.height < 44) && !(e.tagName === "A" && e.closest("p, li")); };
  return {
    largeur: innerWidth,
    defilementHorizontal: document.documentElement.scrollWidth - innerWidth,
    debordent: [...document.querySelectorAll("body *")].filter((e) => visible(e) && e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflowX === "visible" && getComputedStyle(e).display !== "inline").slice(0, 10).map(decrit),
    ciblesSous44px: actions.filter(tropPetit).slice(0, 20).map((e) => { const r = e.getBoundingClientRect(); return `${decrit(e)} ${Math.round(r.width)}×${Math.round(r.height)}`; }),
    sansNom: actions.filter((e) => !nom(e)).map((e) => e.outerHTML.slice(0, 100)),
    imagesSansAlt: [...document.images].filter((i) => !i.hasAttribute("alt")).length,
    nombreDeH1: niveaux.filter((n) => n === 1).length,
    titresSautes: niveaux.some((n, i) => i > 0 && n - niveaux[i - 1] > 1),
    langue: document.documentElement.lang,
  };
})();
