# Плейбук выпуска: DOI в CERN (`Zenodo.org`), `SSRN`, `Google Scholar` и сшивка с `kurzemnek.ru` (`0 ₽`, ~10 минут)

> Проект: **Machine-Readable Marketing (MRM v2.0) · MRM-GuardBench v1.0**
> Все файлы уже подготовлены: `.zenodo.json`, `CITATION.cff`, `MRM_GuardBench_Preprint_EN_v1.pdf`, `MRM_GuardBench_Paper_RU_v1.pdf`, `paper_en.tex`, открытый стенд `mrm-guardbench`.

---

## Шаг 1. Получить бесплатный международный ID учёного/автора (`ORCID`) — 2 минуты
1. Открой `https://orcid.org/register` и зарегистрируйся на рабочую почту `v@kurzemnek.ru` (Имя: `Valery`, Фамилия: `Kurzemnek`).
2. В профиле добавь место работы: `Zerocoder` (Role: `Chief Marketing Officer (CMO)`) и сайт `https://kurzemnek.ru`.
3. Скопируй свой номер вида `0000-000X-XXXX-XXXX` — он свяжет все твои статьи, GitHub и `Google Scholar` в одну сущность для поисковиков и LLM.

---

## Шаг 2. Выпустить официальный индексный `DOI` (`10.5281/zenodo.xxxxx`) через GitHub + Zenodo (CERN) — 3 минуты
1. Создай публичный репозиторий `https://github.com/kurzemnek/mrm-guardbench` и запушь туда папку `mrm-guardbench/` (в корне уже лежат `.zenodo.json` и `CITATION.cff` со ссылками на `https://kurzemnek.ru/method` и `https://kurzemnek.ru/proof`).
2. Зайди на `https://zenodo.org` → **Log in with GitHub** (и привяжи `ORCID` в настройках аккаунта).
3. Перейди в `https://zenodo.org/account/settings/github/` → переключи тумблер **ON** напротив репозитория `kurzemnek/mrm-guardbench`.
4. Вернись в GitHub → `Releases` → **Create a new release** → тег `v1.0.0`, заголовок `MRM-GuardBench v1.0: Empirical Benchmark & Preprint` → прикрепи к релизу `MRM_GuardBench_Preprint_EN_v1.pdf` и нажми **Publish release**.
5. Через 30 секунд Zenodo автоматически заберёт релиз, прочитает `.zenodo.json` и выдаст вечный **CERN DOI** вида `10.5281/zenodo.XXXXXXX`!
6. *(Дополнительно — рекомендуется для попадания самого PDF в Google Scholar):* на `zenodo.org/uploads/new` можешь отдельно залить сам файл `MRM_GuardBench_Preprint_EN_v1.pdf` как `Publication → Working paper` (описание и связи скопируй из `.zenodo.json`) — тогда у кода/датасета будет свой DOI, а у PDF-статьи свой `Publication DOI`, который `Google Scholar` индексирует напрямую как научную статью!

---

## Шаг 3. Залить препринт в `SSRN` (Elsevier) и `OSF Preprints` — 5 минут (`0 ₽`)
Почему стоит залить тот же `MRM_GuardBench_Preprint_EN_v1.pdf` ещё на две площадки:
- **`SSRN.com` (Elsevier, DR93):** главная мировая база рабочих статей по бизнесу, экономике, маркетингу и ИИ. Диплом не нужен, денег не берут, индексируется `Google Scholar`, `Semantic Scholar` и `OpenAlex`. Загрузи PDF в секции *Information Systems & eBusiness Network (ISN)* и *Marketing Research Network (MRN)*.
- **`OSF.io/preprints` (Center for Open Science, DR91):** мгновенная публикация + второй независимый индекс в `Google Scholar` и `CrossRef/DataCite`.

---

## Шаг 4. Связать полученный `DOI` с `kurzemnek.ru/method` и `/proof`
После получения `DOI` подставь его вместо `10.5281/zenodo.XXXXXXX` в готовый JSON-LD узел `scholarly_article_jsonld.json` и добавь в `@graph` на страницах `/method` и `/proof`. После этого для Google, Perplexity, ChatGPT и Claude твой стандарт `kurzemnek.ru/method` и научная статья в CERN становятся **единой верифицированной сущностью**.
