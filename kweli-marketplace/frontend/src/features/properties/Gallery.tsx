"use client";

import { ChevronLeft, ChevronRight } from "lucide-react";
import { useState } from "react";
import type { Photo } from "@/lib/api-client";
import { cn } from "@/lib/cn";

/** One large photograph with the others below it. */
export function Gallery({ images, title }: { images: Photo[]; title: string }) {
  const [index, setIndex] = useState(() => Math.max(images.findIndex((image) => image.is_cover), 0));
  const current = images[index];
  if (!current) return null;
  const describe = (image: Photo, position: number) => image.alt_text ?? `${title}, photograph ${position + 1}`;
  const go = (by: number) => setIndex((index + by + images.length) % images.length);
  const arrow = "absolute top-1/2 flex size-11 -translate-y-1/2 items-center justify-center rounded bg-white text-green-950";
  return (
    <section aria-label="Photographs">
      <div className="relative bg-green-950">
        {/* eslint-disable @next/next/no-img-element -- the API already made three sizes, and the browser picks one */}
        <img
          src={current.url_800}
          srcSet={`${current.url_400} 400w, ${current.url_800} 800w, ${current.url_1600} 1600w`}
          sizes="(min-width: 1280px) 1216px, 100vw"
          alt={describe(current, index)}
          fetchPriority="high"
          className="aspect-[3/2] w-full object-contain md:aspect-[2/1]"
        />
        {images.length > 1 && (
          <>
            <button type="button" aria-label="Previous photograph" onClick={() => go(-1)} className={cn(arrow, "left-3")}>
              <ChevronLeft aria-hidden className="size-6" />
            </button>
            <button type="button" aria-label="Next photograph" onClick={() => go(1)} className={cn(arrow, "right-3")}>
              <ChevronRight aria-hidden className="size-6" />
            </button>
          </>
        )}
        <p aria-live="polite" className="absolute bottom-3 right-3 bg-green-950 px-2 py-1 text-sm text-white">
          <span className="sr-only">Photograph </span>
          {index + 1} of {images.length}
        </p>
      </div>
      {images.length > 1 && (
        <ul className="mt-3 flex gap-2 overflow-x-auto p-1">
          {images.map((image, position) => (
            <li key={image.id} className="shrink-0">
              <button
                type="button"
                aria-label={`Show photograph ${position + 1}`}
                aria-current={position === index ? "true" : undefined}
                onClick={() => setIndex(position)}
                className={cn("block border-2", position === index ? "border-bronze-700" : "border-transparent")}
              >
                <img src={image.url_400} alt="" loading="lazy" className="h-16 w-24 object-cover" />
              </button>
            </li>
          ))}
        </ul>
      )}
      {/* eslint-enable @next/next/no-img-element */}
    </section>
  );
}
