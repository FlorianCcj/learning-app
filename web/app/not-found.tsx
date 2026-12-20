import { useTranslations } from "next-intl";
import Link from "next/link";

export default function NotFound() {
  const t = useTranslations("NotFound");

  return (
    <main className="mx-auto flex w-full max-w-3xl flex-1 flex-col items-start justify-center gap-4 px-6 py-10">
      <h1 className="text-3xl">{t("title")}</h1>
      <Link href="/" className="btn btn-secondary">
        {t("back")}
      </Link>
    </main>
  );
}
