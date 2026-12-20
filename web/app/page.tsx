import { useTranslations } from "next-intl";

export default function Home() {
  const app = useTranslations("App");
  const t = useTranslations("Home");

  return (
    <main className="mx-auto flex w-full max-w-3xl flex-1 flex-col justify-center gap-4 px-6 py-10">
      <h1 className="text-3xl">{app("name")}</h1>
      <p className="text-lg">{app("description")}</p>
      <p className="text-muted">{t("soon")}</p>
    </main>
  );
}
