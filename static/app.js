/* ============================================================
   PAGE SCRIPT : used by all pages
   ============================================================ */
// Send forms in the background and redraw the page, so the screen does not jump.
let busy = false;

/* ============================================================
   COMPUTER'S TURN
   ============================================================ */
// A form marked data-auto sends itself after a pause (used for the CPU's turn).
function startTimers() {
  for (const form of document.querySelectorAll("form[data-auto]")) {
    setTimeout(() => form.isConnected && form.requestSubmit(), Number(form.dataset.auto));
  }
}
startTimers();

/* ============================================================
   BUTTON CLICKS (form submit)
   ============================================================ */
document.addEventListener("submit", async (event) => {
  if (event.target.hasAttribute("data-plain")) return;   // normal page change
  event.preventDefault();
  if (busy) return;                        // ignore clicks while the CPU is thinking
  busy = true;
  const data = new URLSearchParams(new FormData(event.target, event.submitter));
  try {
    // every form in this site posts to the page it is on
    const reply = await fetch(location.pathname, { method: "POST", body: data });
    if (!reply.ok) throw new Error(reply.status);
    const page = new DOMParser().parseFromString(await reply.text(), "text/html");
    const y = window.scrollY;
    document.body.innerHTML = page.body.innerHTML;
    window.scrollTo(0, y);
    startTimers();
  } catch (error) {
    location.reload();                     // e.g. the server was restarted
  } finally {
    busy = false;
  }
});
