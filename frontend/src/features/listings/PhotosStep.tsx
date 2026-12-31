"use client";

import { ArrowLeft, ArrowRight } from "lucide-react";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { FormMessage } from "@/components/ui/form-message";
import { send, type Listing, type Photo, type Reference } from "@/lib/api-client";
import { PHOTO_TYPES, uploadFile } from "@/lib/upload";
import { useAction } from "@/lib/use-form";
import { nextStep, isUnfinished, stepLink } from "./steps";
import { UploadBox } from "./UploadBox";
import { useUploads } from "./use-uploads";

export function PhotosStep({ listing, limits }: { listing: Listing; limits: Reference["limits"] }) {
  const router = useRouter();
  const { run, busy, problem } = useAction();
  const uploads = useUploads(async (file, onProgress) => {
    const upload_key = await uploadFile("property_image", file, onProgress);
    await send("POST", `/properties/${listing.id}/images`, { upload_key });
  });
  const images = listing.images;
  const blocked = busy || uploads.busy;

  /** The API takes the whole arrangement at once: order, cover and descriptions. */
  const arrange = (photos: Photo[]) =>
    run(async () => {
      const changes = photos.map(({ id, alt_text, is_cover }, sort_order) => ({ id, alt_text, is_cover, sort_order }));
      await send("PATCH", `/properties/${listing.id}/images`, { images: changes });
      router.refresh();
    });

  function move(index: number, by: 1 | -1) {
    const photos = [...images];
    const [photo] = photos.splice(index, 1);
    if (photo) photos.splice(index + by, 0, photo);
    return arrange(photos);
  }

  function describe(photo: Photo, text: string) {
    const alt_text = text.trim() || null;
    if (alt_text !== photo.alt_text) void arrange(images.map((other) => (other.id === photo.id ? { ...other, alt_text } : other)));
  }

  const remove = (photo: Photo) =>
    run(async () => {
      await send("DELETE", `/properties/${listing.id}/images/${photo.id}`);
      router.refresh();
    });

  return (
    <div className="grid gap-6">
      <UploadBox
        label="Add photographs"
        hint={`JPEG, PNG or WebP, at least 1200 pixels wide and at most 15 MB each. Add ${limits.min_images} to ${limits.max_images}. We remove the hidden location that phones store in pictures.`}
        accept={PHOTO_TYPES}
        multiple
        state={uploads}
      />
      <FormMessage problem={problem} success={undefined} />
      <p>
        {images.length} of at least {limits.min_images} photographs added.
      </p>
      <ul className="grid gap-5 sm:grid-cols-2">
        {images.map((photo, index) => {
          const name = `photograph ${index + 1}`;
          return (
            <li key={photo.id} className="overflow-hidden rounded border border-green-900/20 bg-white">
              <div className="relative">
                {/* eslint-disable-next-line @next/next/no-img-element -- the API already made small sizes */}
                <img src={photo.url_800} alt={photo.alt_text ?? `Your ${name}`} loading="lazy" className="aspect-[3/2] w-full object-cover" />
                {photo.is_cover && <span className="absolute left-3 top-3 bg-champagne-300 px-2 py-1 text-xs font-medium">Cover</span>}
              </div>
              <div className="grid gap-3 p-4">
                <label className="grid gap-1.5 text-sm font-semibold">
                  What does it show?
                  <input
                    name="alt_text"
                    defaultValue={photo.alt_text ?? ""}
                    maxLength={120}
                    placeholder="Front of the house from the road"
                    onBlur={(event) => describe(photo, event.target.value)}
                    className="min-h-11 rounded border border-ink-600 px-3 text-base font-normal"
                  />
                </label>
                <div className="flex flex-wrap gap-2">
                  <Button variant="outline" className="px-3" aria-label={`Move ${name} earlier`} disabled={blocked || index === 0} onClick={() => move(index, -1)}>
                    <ArrowLeft aria-hidden className="size-4" />
                  </Button>
                  <Button
                    variant="outline"
                    className="px-3"
                    aria-label={`Move ${name} later`}
                    disabled={blocked || index === images.length - 1}
                    onClick={() => move(index, 1)}
                  >
                    <ArrowRight aria-hidden className="size-4" />
                  </Button>
                  {!photo.is_cover && (
                    <Button
                      variant="outline"
                      aria-label={`Make cover: ${name}`}
                      disabled={blocked}
                      onClick={() => arrange(images.map((other) => ({ ...other, is_cover: other.id === photo.id })))}
                    >
                      Make cover
                    </Button>
                  )}
                  <Button variant="outline" aria-label={`Delete ${name}`} disabled={blocked} onClick={() => remove(photo)}>
                    Delete
                  </Button>
                </div>
              </div>
            </li>
          );
        })}
      </ul>
      {isUnfinished(listing.status) && (
        <Button className="justify-self-start" disabled={uploads.busy} onClick={() => router.push(stepLink(listing, nextStep("photos")))}>
          Continue
        </Button>
      )}
    </div>
  );
}
