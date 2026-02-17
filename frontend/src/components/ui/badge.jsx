import { cn } from "../../lib/utils";

const palette = {
  Critical: "bg-danger/15 text-danger border-danger/25",
  Moderate: "bg-warning/15 text-warning border-warning/25",
  Optimized: "bg-success/15 text-success border-success/25",
  pending: "bg-muted text-muted-foreground border-border",
  processing: "bg-primary/15 text-primary border-primary/25",
  completed: "bg-success/15 text-success border-success/25",
  failed: "bg-danger/15 text-danger border-danger/25"
};

export function Badge({ tone = "pending", className, ...props }) {
  const toneClass = palette[tone] || palette.pending;
  return (
    <span
      className={cn("inline-flex items-center rounded-full border px-2.5 py-1 text-xs font-semibold", toneClass, className)}
      {...props}
    />
  );
}
