const form = document.querySelector("#prediction");
const result = form.querySelector("output");
form.addEventListener("input", () => { result.textContent = ""; });
form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const values = {};
  for (const [key, value] of new FormData(form)) {
    values[key] = Number(value);
    if (!(values[key] > 0)) {
      result.textContent = "Mỗi số đo cần lớn hơn 0 cm.";
      form.elements[key].focus();
      return;
    }
  }
  const button = form.querySelector("button");
  button.disabled = true;
  result.textContent = "Đang dự đoán…";
  try {
    const response = await fetch(form.action, {
      method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(values)
    });
    if (response.status === 401) {
      location.assign('/login?next=iris');
      return;
    }
    if (!response.ok) throw new Error();
    const {species} = await response.json();
    if ([...new FormData(form)].every(([key, value]) => Number(value) === values[key])) {
      result.textContent = "Loài dự đoán: Iris " + species + ".";
    }
  } catch {
    result.textContent = "Chưa thể dự đoán. Bạn hãy thử lại.";
  } finally {
    button.disabled = false;
  }
});
