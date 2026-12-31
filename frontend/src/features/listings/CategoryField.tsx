import { ChoiceField } from "@/components/ui/field";
import type { Reference } from "@/lib/api-client";

type Props = { categories: Reference["categories"]; value: string; onChange: (value: string) => void; error?: string };

export function CategoryField({ categories, value, onChange, error }: Props) {
  return (
    <ChoiceField
      legend="What are you selling?"
      name="category_code"
      choices={categories.map((category) => ({ value: category.code, label: category.name }))}
      value={value}
      onChange={onChange}
      error={error}
    />
  );
}
