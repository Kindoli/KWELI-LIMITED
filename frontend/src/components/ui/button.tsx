import { cva, type VariantProps } from "class-variance-authority";
import { Slot } from "radix-ui";
import type { ComponentProps } from "react";
import { cn } from "@/lib/cn";

const buttonStyles = cva(
  "inline-flex min-h-11 items-center justify-center gap-2 rounded px-5 text-sm font-semibold transition-colors disabled:pointer-events-none disabled:opacity-60",
  {
    variants: {
      variant: {
        primary: "bg-gold-500 text-green-950 hover:bg-champagne-300",
        secondary: "bg-green-900 text-white hover:bg-green-950",
        outline: "border border-green-900/40 text-green-900 hover:border-green-900",
        outlineOnDark: "border border-champagne-300/60 text-champagne-300 hover:border-champagne-300",
      },
    },
    defaultVariants: { variant: "primary" },
  },
);

type ButtonProps = ComponentProps<"button"> & VariantProps<typeof buttonStyles> & { asChild?: boolean };

/** With asChild, the button's look is given to the element inside it, such as a link. */
export function Button({ className, variant, asChild = false, ...props }: ButtonProps) {
  const Component = asChild ? Slot.Root : "button";
  return <Component className={cn(buttonStyles({ variant }), className)} {...props} />;
}
