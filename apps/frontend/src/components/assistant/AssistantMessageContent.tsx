import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

type AssistantMessageContentProps = {
  content: string;
  variant: "user" | "assistant";
};

export default function AssistantMessageContent({
  content,
  variant,
}: AssistantMessageContentProps) {
  if (variant === "user") {
    return <span className="whitespace-pre-wrap break-words">{content}</span>;
  }

  return (
    <div className="assistant-markdown break-words">
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          a: ({ href, children }) => (
            <a
              href={href}
              target="_blank"
              rel="noopener noreferrer"
              className="font-medium text-sky-600 underline decoration-sky-400/50 underline-offset-2 hover:text-sky-700 dark:text-sky-400 dark:hover:text-sky-300"
            >
              {children}
            </a>
          ),
        }}
      >
        {content}
      </ReactMarkdown>
    </div>
  );
}
