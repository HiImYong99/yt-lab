const supportForm = document.querySelector("#support-form");
const submitInquiry = supportForm.querySelector('button[type="submit"]');
const gameField = supportForm.elements.game;
const typeField = supportForm.elements.type;
const messageField = supportForm.elements.message;
const successNotice = document.querySelector("#support-success");
const errorNotice = document.querySelector("#support-error");
const sendLabel = submitInquiry.querySelector("[data-send-label]");
const sendWait = submitInquiry.querySelector("[data-send-wait]");

const linkedGame = new URLSearchParams(location.search).get("game");
if (Array.from(gameField.options).some(option => option.value && option.value === linkedGame)) {
  gameField.value = linkedGame;
}

messageField.addEventListener("input", () => messageField.setCustomValidity(""));

supportForm.addEventListener("submit", async event => {
  event.preventDefault();
  if (submitInquiry.disabled || supportForm.elements._honey.value) return;

  const message = messageField.value.trim();
  if (message.length < 3) {
    const short = { ko: "문의 내용을 세 글자 이상 입력해 주세요.", ja: "お問い合わせ内容を3文字以上ご入力ください。" };
    messageField.setCustomValidity(short[document.documentElement.lang] ?? "Enter at least three characters.");
    messageField.reportValidity();
    return;
  }

  const data = Object.fromEntries(new FormData(supportForm));
  data.game = gameField.selectedOptions[0].textContent.trim();
  data.type = typeField.selectedOptions[0].textContent.trim();
  data.email = data.email.trim();
  data.message = message;
  data._subject = "YT Lab 문의 - " + data.game + " / " + data.type;

  successNotice.hidden = true;
  errorNotice.hidden = true;
  submitInquiry.disabled = true;
  sendLabel.hidden = true;
  sendWait.hidden = false;

  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 15000);

  try {
    const response = await fetch(supportForm.dataset.endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify(data),
      signal: controller.signal,
    });
    if (!response.ok) throw new Error("Form delivery failed");
    const result = await response.json();
    if (result.success !== true && result.success !== "true") throw new Error("Form delivery failed");

    supportForm.reset();
    successNotice.hidden = false;
  } catch {
    errorNotice.hidden = false;
  } finally {
    clearTimeout(timeout);
    submitInquiry.disabled = false;
    sendLabel.hidden = false;
    sendWait.hidden = true;
  }
});
