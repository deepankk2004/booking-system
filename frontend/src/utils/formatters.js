export function formatCurrency(amount) {
  const num = Number(amount || 0);
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 2,
  }).format(num);
}

export function formatDateTime(isoString) {
  if (!isoString) return "—";
  const date = new Date(isoString);
  return new Intl.DateTimeFormat("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(date);
}

export function toDateTimeLocalInput(isoString) {
  if (!isoString) return "";
  const date = new Date(isoString);
  const offsetMs = date.getTimezoneOffset() * 60000;
  return new Date(date.getTime() - offsetMs).toISOString().slice(0, 16);
}

export const CATEGORY_STYLES = {
  concert: {
    label: "Concert",
    badge: "bg-fuchsia-100 text-fuchsia-700 border-fuchsia-200",
    banner: "from-fuchsia-600 via-purple-600 to-indigo-600",
  },
  conference: {
    label: "Conference",
    badge: "bg-sky-100 text-sky-700 border-sky-200",
    banner: "from-sky-600 via-blue-600 to-indigo-700",
  },
  sports: {
    label: "Sports",
    badge: "bg-emerald-100 text-emerald-700 border-emerald-200",
    banner: "from-emerald-600 via-teal-600 to-cyan-700",
  },
  theatre: {
    label: "Theatre",
    badge: "bg-amber-100 text-amber-800 border-amber-200",
    banner: "from-amber-600 via-orange-600 to-rose-600",
  },
  other: {
    label: "Other",
    badge: "bg-slate-100 text-slate-700 border-slate-200",
    banner: "from-slate-700 via-slate-800 to-slate-900",
  },
};
