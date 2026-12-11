import { Calendar, MapPin, Ticket, Users } from "lucide-react";
import {
  CATEGORY_STYLES,
  formatCurrency,
  formatDateTime,
} from "../utils/formatters";

export default function EventCard({ event, onBookClick }) {
  const style = CATEGORY_STYLES[event.category] || CATEGORY_STYLES.other;
  const hasStarted = new Date(event.date_time) <= new Date();
  const isSoldOut = event.seats_available <= 0;
  const isDisabled = isSoldOut || hasStarted;

  let buttonLabel = "Book Tickets";
  if (hasStarted) buttonLabel = "Event Started";
  else if (isSoldOut) buttonLabel = "Sold Out";

  return (
    <article className="flex flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm transition hover:-translate-y-0.5 hover:shadow-md">
      <div
        className={`relative bg-gradient-to-r ${style.banner} px-5 py-4 text-white`}
      >
        <div className="flex items-center justify-between gap-2">
          <span className="rounded-full bg-white/20 px-2.5 py-0.5 text-xs font-semibold backdrop-blur-sm">
            {style.label}
          </span>
          <span className="font-mono text-xs font-medium text-white/90">
            {event.event_code}
          </span>
        </div>
        <h3 className="mt-3 line-clamp-1 text-lg font-bold tracking-tight">
          {event.name}
        </h3>
      </div>

      <div className="flex flex-1 flex-col justify-between p-5">
        <div className="space-y-2.5 text-sm text-slate-600">
          <div className="flex items-start gap-2">
            <MapPin className="mt-0.5 h-4 w-4 shrink-0 text-slate-400" />
            <span>{event.venue}</span>
          </div>
          <div className="flex items-center gap-2">
            <Calendar className="h-4 w-4 shrink-0 text-slate-400" />
            <span>{formatDateTime(event.date_time)}</span>
          </div>
          <div className="flex items-center justify-between pt-1">
            <div className="flex items-center gap-1.5">
              <Users className="h-4 w-4 text-slate-400" />
              <span
                className={`font-medium ${
                  isSoldOut
                    ? "text-rose-600"
                    : event.seats_available <= 15
                    ? "text-amber-600"
                    : "text-emerald-700"
                }`}
              >
                {isSoldOut
                  ? "0 seats left"
                  : `${event.seats_available} seats available`}
              </span>
            </div>
            <span className="text-lg font-bold text-slate-900">
              {formatCurrency(event.ticket_price)}
            </span>
          </div>
        </div>

        <button
          type="button"
          disabled={isDisabled}
          onClick={() => onBookClick(event)}
          className={`mt-5 inline-flex w-full items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-sm font-semibold transition ${
            isDisabled
              ? "cursor-not-allowed bg-slate-100 text-slate-400"
              : "bg-indigo-600 text-white shadow-sm hover:bg-indigo-700"
          }`}
        >
          <Ticket className="h-4 w-4" />
          <span>{buttonLabel}</span>
        </button>
      </div>
    </article>
  );
}
