import { HttpClient } from "@angular/common/http";
import { inject, Injectable, isDevMode } from "@angular/core";
import type { Translation, TranslocoLoader } from "@jsverse/transloco";
import { provideTransloco } from "@jsverse/transloco";
import { provideTranslocoLocale } from "@jsverse/transloco-locale";
import { provideTranslocoMessageformat } from "@jsverse/transloco-messageformat";
import { provideTranslocoPersistLang } from "@jsverse/transloco-persist-lang";

@Injectable({ providedIn: "root" })
/**
 * TranslocoLoader using HTTP to load translation jsons.
 * @see https://jsverse.gitbook.io/transloco/getting-started/installation#transloco-loader
 */
class TranslocoHttpLoader implements TranslocoLoader {
  private http = inject(HttpClient);

  getTranslation(lang: string) {
    return this.http.get<Translation>(`i18n/${lang}.json`);
  }
}

/**
 * Base config for transloco.
 */
export const translocoConfig = {
  availableLangs: [
    { id: "de", label: "Deutsch" },
    { id: "en", label: "English" },
  ],
  defaultLang: "de",
  reRenderOnLangChange: true,
};

/**
 * All providers to use transloco as main translation framework.
 */
export const translocoProviders = [
  provideTransloco({
    config: {
      ...translocoConfig,
      prodMode: !isDevMode(),
    },
    loader: TranslocoHttpLoader,
  }),
  provideTranslocoLocale({
    langToLocaleMapping: {
      de: "de-DE",
      en: "en-US",
    },
  }),
  provideTranslocoMessageformat(),
  provideTranslocoPersistLang({
    storage: { useValue: localStorage },
    storageKey: "mex_drop_language",
  }),
];
