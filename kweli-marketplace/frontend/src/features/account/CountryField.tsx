import { SelectField } from "@/components/ui/field";
import type { Country } from "@/lib/countries";

type Props = { countries: Country[]; error?: string; defaultValue?: string };

export function CountryField({ countries, error, defaultValue = "" }: Props) {
  return (
    <SelectField label="Country where you live (optional)" name="country_code" autoComplete="country" defaultValue={defaultValue} error={error}>
      <option value="">Choose a country</option>
      {countries.map(({ code, name }) => (
        <option key={code} value={code}>
          {name}
        </option>
      ))}
    </SelectField>
  );
}
