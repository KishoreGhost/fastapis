import { cn } from "../../lib/utils";

export function Progress({ value = 0, className }) {
  const safeValue = Math.max(0, Math.min(100, value));
  return (
    <div className={cn("relative h-2 w-full overflow-hidden rounded-full bg-muted", className)}>
      <div className="h-full bg-primary transition-all duration-500" style={{ width: `${safeValue}%` }} />
    </div>
  );
}
