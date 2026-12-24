import ReactMarkdown, { type Components } from "react-markdown";
import remarkBreaks from "remark-breaks";
import { remarkHighlight } from "@/lib/highlight";

// Un titre écrit dans une carte n'est pas un titre de la page.
const Title: Components["h1"] = ({ children }) => (
  <p>
    <strong>{children}</strong>
  </p>
);

const COMPONENTS: Components = {
  h1: Title,
  h2: Title,
  h3: Title,
  h4: Title,
  h5: Title,
  h6: Title,
  // Pas d'image en première version (D-49), et jamais d'appel à un autre site.
  img: ({ alt }) => alt,
  a: ({ href, children }) => (
    <a href={href} target="_blank" rel="noopener noreferrer nofollow" className="underline">
      {children}
    </a>
  ),
};

/** Le texte d'une carte, mis en forme. Le HTML qu'il contient s'affiche, il ne s'exécute pas. */
export function Markdown({ children }: { children: string }) {
  return (
    <div className="markdown">
      <ReactMarkdown remarkPlugins={[remarkBreaks, remarkHighlight]} components={COMPONENTS}>
        {children}
      </ReactMarkdown>
    </div>
  );
}
