"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { CheckboxField, Field, SelectField, TextAreaField } from "@/components/ui/field";
import { FormMessage } from "@/components/ui/form-message";
import { ApiError, type District, type Listing, type Place } from "@/lib/api-client";
import { positionOf, textOf } from "@/lib/form-values";
import { SaveButtons } from "./SaveButtons";
import { useListingForm } from "./use-listing-form";

type Props = { listing: Listing; districts: District[]; places: Place[] };

export function LocationStep({ listing, districts, places }: Props) {
  const saved = listing.location;
  const [district, setDistrict] = useState(saved?.district ?? "");
  const [position, setPosition] = useState(saved?.latitude ? `${saved.latitude}, ${saved.longitude}` : "");
  const [deviceProblem, setDeviceProblem] = useState("");

  const form = useListingForm(listing, "location", (data) => {
    if (!district) throw new ApiError(0, "missing", "", { "location.district": "Choose a district." });
    const point = positionOf(position);
    if (point === "unclear") {
      throw new ApiError(0, "unclear", "", { location: "Write two numbers with a comma between them, such as 0.3476, 32.5825." });
    }
    return {
      location: {
        district,
        place: textOf(data, "place"),
        address: textOf(data, "address"),
        ...point,
        show_exact: data.get("show_exact") === "on",
      },
    };
  });

  function takeDevicePosition() {
    setDeviceProblem("");
    if (!navigator.geolocation) return setDeviceProblem("This browser cannot give a position.");
    navigator.geolocation.getCurrentPosition(
      ({ coords }) => setPosition(`${coords.latitude.toFixed(6)}, ${coords.longitude.toFixed(6)}`),
      () => setDeviceProblem("Your device did not give a position. Copy it from Google Maps instead."),
      { enableHighAccuracy: true, timeout: 15000 },
    );
  }

  const fields = form.problem?.fields ?? {};
  const districtName = districts.find((option) => option.slug === district)?.name;
  const nearby = places.filter((place) => place.district === districtName);
  const pointProblem = fields.position ?? fields["location.latitude"] ?? fields["location.longitude"] ?? fields.location;
  return (
    <form {...form.formProps} className="grid gap-5">
      <FormMessage problem={form.problem} success={form.success} />
      <SelectField
        label="District"
        name="district"
        value={district}
        onChange={(event) => setDistrict(event.target.value)}
        error={fields["location.district"] ?? fields.district}
      >
        <option value="">Choose a district</option>
        {districts.map((option) => (
          <option key={option.slug} value={option.slug}>
            {option.name}
          </option>
        ))}
      </SelectField>
      {nearby.length > 0 && (
        // The key makes a new box for each district, so an old place cannot stay chosen
        <SelectField key={district} label="Place" name="place" defaultValue={saved?.place ?? ""} error={fields["location.place"] ?? fields.place}>
          <option value="">Another place in {districtName}</option>
          {nearby.map((place) => (
            <option key={place.slug} value={place.slug}>
              {place.name}
            </option>
          ))}
        </SelectField>
      )}
      <TextAreaField
        label="Address or directions"
        hint="Only KWELI sees this."
        name="address"
        maxLength={1000}
        defaultValue={saved?.address ?? ""}
        error={fields["location.address"] ?? fields.address}
      />
      <Field
        label="Map position"
        hint="In Google Maps, right-click the property, or press and hold on a phone. Copy the two numbers and paste them here."
        name="position"
        placeholder="0.3476, 32.5825"
        value={position}
        onChange={(event) => setPosition(event.target.value)}
        error={pointProblem}
      />
      <div>
        <Button type="button" variant="outline" onClick={takeDevicePosition}>
          I am at the property now
        </Button>
        <p role="status" className="mt-2 text-sm text-ink-600">
          {deviceProblem}
        </p>
      </div>
      <CheckboxField
        label="Show buyers the exact position"
        hint="If you leave this empty, buyers see a point between 300 and 900 metres away."
        name="show_exact"
        defaultChecked={saved?.show_exact ?? false}
      />
      <SaveButtons listing={listing} form={form} />
    </form>
  );
}
