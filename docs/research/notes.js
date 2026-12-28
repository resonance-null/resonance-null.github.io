const swap = document.querySelector(".experiment");
if (swap) {
  const group = swap.querySelector("[role=group]");
  const labels = swap.querySelectorAll("svg > text");
  const status = swap.querySelector("output");
  const ket = i => "|" + i.toString(2).padStart(2, "0") + "⟩";
  group.hidden = false;
  group.addEventListener("click", event => {
    const button = event.target.closest("button");
    if (!button) return;
    const i = Number(button.dataset.ket);
    const j = ((i & 1) << 1) | (i >> 1);
    for (const b of group.children) b.setAttribute("aria-pressed", String(b === button));
    for (const wire of swap.querySelectorAll("[data-wire]"))
      wire.classList.toggle("lit", Number(wire.dataset.wire) === i);
    status.textContent = [i === j ? status.dataset.same : status.dataset.diff,
      labels[0].textContent + " " + ket(i), "SWAP " + ket(j)].join(" · ");
  });
}
const phase = document.querySelector(".phase");
if (phase) {
  const angle = phase.querySelector("input");
  angle.hidden = false;
  angle.addEventListener("input", () => {
    phase.querySelector("b").textContent = angle.value + "°";
    phase.querySelector("output").textContent =
      ((1 + Math.cos(+angle.value * Math.PI / 180)) / 2).toFixed(2);
  });
}
