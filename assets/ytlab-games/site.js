const languageSwitch = document.querySelector("#language-switch");
const gameList = document.querySelector(".game-list");
const sortControls = document.querySelector(".catalog-sort");
const sortButtons = Array.from(sortControls?.querySelectorAll("[data-sort]") ?? []);
const recommendedGames = Array.from(gameList?.children ?? []);
let gameOrder = "recommended";
const titleKo = document.title;
const titleEn = document.documentElement.dataset.titleEn ?? "YTLab Games | Mobile indie game studio";
const localizedLinks = Array.from(document.querySelectorAll("[data-href-en]"), link => ({
  link,
  ko: link.getAttribute("href"),
  en: link.dataset.hrefEn,
}));
const localizedLabels = Array.from(document.querySelectorAll("[data-label-en]"), element => ({
  element,
  ko: element.getAttribute("aria-label"),
  en: element.dataset.labelEn,
}));

const localizedTexts = Array.from(document.querySelectorAll("[data-text-en]"), element => ({
  element,
  ko: element.textContent,
  en: element.dataset.textEn,
}));

function sortGames() {
  const language = document.documentElement.lang;
  let games = recommendedGames;
  if (gameOrder === "name") {
    const nameOf = game => game.querySelector('.game-name [data-lang="' + language + '"]').textContent.trim();
    const collator = new Intl.Collator(language);
    games = [...recommendedGames].sort((first, second) => collator.compare(nameOf(first), nameOf(second)));
  }

  gameList.append(...games);
  sortButtons.forEach(button => {
    button.setAttribute("aria-pressed", String(button.dataset.sort === gameOrder));
  });
}

function setLanguage(language) {
  document.documentElement.lang = language;
  document.title = language === "ko" ? titleKo : titleEn;
  languageSwitch.textContent = language === "ko" ? "EN" : "한국어";
  languageSwitch.ariaLabel = language === "ko" ? "Switch to English" : "한국어로 보기";

  localizedLinks.forEach(entry => entry.link.setAttribute("href", entry[language]));
  localizedLabels.forEach(entry => entry.element.setAttribute("aria-label", entry[language]));
  localizedTexts.forEach(entry => { entry.element.textContent = entry[language]; });
  if (gameOrder === "name") sortGames();
}

let savedLanguage;
try {
  savedLanguage = localStorage.getItem("yt_lang");
} catch {
  // The browser may block storage.
}
const defaultLanguage = navigator.language.startsWith("en") ? "en" : "ko";
setLanguage(savedLanguage === "en" || savedLanguage === "ko" ? savedLanguage : defaultLanguage);

languageSwitch.hidden = false;
languageSwitch.addEventListener("click", () => {
  const language = document.documentElement.lang === "ko" ? "en" : "ko";
  setLanguage(language);
  try {
    localStorage.setItem("yt_lang", language);
  } catch {
    // The current page can still switch languages.
  }
});

if (sortControls) sortControls.hidden = false;
sortButtons.forEach(button => {
  button.addEventListener("click", () => {
    gameOrder = button.dataset.sort;
    sortGames();
  });
});
