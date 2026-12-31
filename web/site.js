// Used by the home page and the review page.
// Every map with bomb sites, from the game's own data: pictures, place names and where they are.
const maps = fetch("https://valorant-api.com/v1/maps").then(reply => reply.json()).then(all => all.data.filter(map => map.tacticalDescription));
maps.catch(() => {});
(() => {
  const header = document.querySelector("header");
  const solid = () => header.classList.toggle("down", scrollY > 24);
  addEventListener("scroll", solid, { passive: true }); solid();
  // The logo draws itself once when the page opens, and again when you point at it.
  for (const logo of document.querySelectorAll(".logo")) {
    const home = logo.parentElement;
    home.onpointerenter = () => home.append(logo);  // putting it back in starts its animation over
  }

  /* A new map behind the headline every 10 seconds. Each picture is a few MB, so the next one loads
     only while it would be seen, and never for people who save data or reduce motion. */
  async function rotateMaps() {
    if (navigator.connection?.saveData || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const wait = ms => new Promise(done => setTimeout(done, ms));
    const splashes = (await maps).map(map => map.splash);
    let now = document.querySelector(".photo"), i = splashes.indexOf(now.src);
    while (true) {
      await wait(10000);
      while (document.hidden || !now.offsetParent || scrollY > innerHeight) await wait(1000);
      const next = now.cloneNode();
      next.src = splashes[i = (i + 1) % splashes.length];
      try { await next.decode(); } catch { continue; }  // skip a picture that fails
      next.style.opacity = 0;
      now.after(next);
      next.offsetWidth;  // makes the fade start from 0
      next.style.opacity = 1;
      await wait(1200);
      now.remove(); now = next;
    }
  }
  rotateMaps().catch(() => {});  // Haven stays if the map list can't load
})();
