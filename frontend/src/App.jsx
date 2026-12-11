import { useCallback, useEffect, useState } from "react";
import { Calendar, CheckCircle2, Sparkles, Ticket, Users } from "lucide-react";
import {
  api,
  clearAuthSession,
  getStoredToken,
  getStoredUser,
  saveAuthSession,
} from "./api/client";
import AdminPanel from "./components/AdminPanel";
import AuthPage from "./components/AuthPage";
import BookingModal from "./components/BookingModal";
import EventCard from "./components/EventCard";
import MyBookingsPage from "./components/MyBookingsPage";
import Navbar from "./components/Navbar";
import SearchFilterBar from "./components/SearchFilterBar";

const INITIAL_FILTERS = {
  name: "",
  venue: "",
  category: "",
  min_price: "",
  max_price: "",
  date_from: "",
  date_to: "",
};

export default function App() {
  const [user, setUser] = useState(() => getStoredUser());
  const [activeTab, setActiveTab] = useState("events");
  const [events, setEvents] = useState([]);
  const [adminEvents, setAdminEvents] = useState([]);
  const [includePastAdmin, setIncludePastAdmin] = useState(false);
  const [bookings, setBookings] = useState([]);
  const [filters, setFilters] = useState(INITIAL_FILTERS);
  const [loadingEvents, setLoadingEvents] = useState(false);
  const [loadingBookings, setLoadingBookings] = useState(false);
  const [selectedEvent, setSelectedEvent] = useState(null);
  const [toast, setToast] = useState(null);

  const showToast = useCallback((message, type = "success") => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 4000);
  }, []);

  const handleLogout = useCallback(() => {
    clearAuthSession();
    setUser(null);
    setEvents([]);
    setBookings([]);
    setActiveTab("events");
  }, []);

  const fetchUpcomingEvents = useCallback(
    async (activeFilters = null) => {
      setLoadingEvents(true);
      try {
        const hasFilters =
          activeFilters &&
          Object.values(activeFilters).some((v) => String(v).trim() !== "");
        const data = hasFilters
          ? await api.searchEvents(activeFilters)
          : await api.listEvents();
        setEvents(data);
      } catch (err) {
        if (err.status === 401) {
          handleLogout();
        } else {
          showToast(err.message, "error");
        }
      } finally {
        setLoadingEvents(false);
      }
    },
    [handleLogout, showToast]
  );

  const fetchAdminEvents = useCallback(
    async (withPast) => {
      if (!user?.is_admin) return;
      try {
        const data = await api.listEvents(
          withPast ? { include_past: "true" } : undefined
        );
        setAdminEvents(data);
      } catch (err) {
        showToast(err.message, "error");
      }
    },
    [user, showToast]
  );

  const fetchBookings = useCallback(async () => {
    setLoadingBookings(true);
    try {
      const data = await api.myBookings();
      setBookings(data);
    } catch (err) {
      if (err.status === 401) {
        handleLogout();
      } else {
        showToast(err.message, "error");
      }
    } finally {
      setLoadingBookings(false);
    }
  }, [handleLogout, showToast]);

  useEffect(() => {
    const token = getStoredToken();
    if (!token) return;

    api
      .me()
      .then((profile) => {
        saveAuthSession(token, profile);
        setUser(profile);
      })
      .catch(() => {
        handleLogout();
      });
  }, [handleLogout]);

  useEffect(() => {
    if (!user) return;
    fetchUpcomingEvents(filters);
    fetchBookings();
    if (user.is_admin) {
      fetchAdminEvents(includePastAdmin);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user]);

  const handleAuthSuccess = (accessToken, authenticatedUser) => {
    saveAuthSession(accessToken, authenticatedUser);
    setUser(authenticatedUser);
    setActiveTab("events");
  };

  const handleConfirmBooking = async (eventId, tickets) => {
    const booking = await api.bookEvent(eventId, tickets);
    setSelectedEvent(null);
    showToast(
      `Booked ${booking.tickets} ticket(s) for ${booking.event.name}!`
    );
    await Promise.all([
      fetchUpcomingEvents(filters),
      fetchBookings(),
      user?.is_admin ? fetchAdminEvents(includePastAdmin) : Promise.resolve(),
    ]);
  };

  const handleCancelBooking = async (bookingId) => {
    try {
      const updated = await api.cancelBooking(bookingId);
      showToast(`Cancelled booking #${updated.id}. Seats restored.`);
      await Promise.all([
        fetchUpcomingEvents(filters),
        fetchBookings(),
        user?.is_admin ? fetchAdminEvents(includePastAdmin) : Promise.resolve(),
      ]);
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  const refreshAdminAndEvents = async (withPast = includePastAdmin) => {
    await Promise.all([
      fetchUpcomingEvents(filters),
      fetchAdminEvents(withPast),
    ]);
  };

  const handleCreateEvent = async (payload) => {
    const created = await api.createEvent(payload);
    showToast(`Created event "${created.name}".`);
    await refreshAdminAndEvents();
  };

  const handleUpdateEvent = async (id, payload) => {
    const updated = await api.updateEvent(id, payload);
    showToast(`Updated event "${updated.name}".`);
    await refreshAdminAndEvents();
  };

  const handleDeleteEvent = async (id, name) => {
    if (!window.confirm(`Delete event "${name}"? This cannot be undone.`)) {
      return;
    }
    try {
      await api.deleteEvent(id);
      showToast(`Deleted event "${name}".`);
      await refreshAdminAndEvents();
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  const handleAddSeats = async (id, seats) => {
    const updated = await api.addSeats(id, seats);
    showToast(`Added ${seats} seats to "${updated.name}".`);
    await refreshAdminAndEvents();
  };

  if (!user) {
    return <AuthPage onAuthSuccess={handleAuthSuccess} />;
  }

  const totalSeats = events.reduce((sum, e) => sum + e.seats_available, 0);
  const confirmedBookings = bookings.filter(
    (b) => b.status === "confirmed"
  ).length;

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <Navbar
        user={user}
        activeTab={activeTab}
        onTabChange={setActiveTab}
        onLogout={handleLogout}
      />

      {toast && (
        <div className="fixed bottom-5 right-5 z-50">
          <div
            className={`flex items-center gap-2 rounded-xl px-4 py-3 text-sm font-medium text-white shadow-lg ${
              toast.type === "error" ? "bg-rose-600" : "bg-slate-900"
            }`}
          >
            <CheckCircle2 className="h-4 w-4 text-emerald-400" />
            <span>{toast.message}</span>
          </div>
        </div>
      )}

      <main className="mx-auto max-w-7xl space-y-8 px-4 py-8 sm:px-6 lg:px-8">
        {activeTab === "events" && (
          <>
            <section className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-indigo-700 via-violet-700 to-slate-900 p-8 text-white shadow-lg">
              <div className="max-w-2xl space-y-3">
                <div className="inline-flex items-center gap-1.5 rounded-full bg-white/15 px-3 py-1 text-xs font-semibold uppercase tracking-wider text-indigo-100">
                  <Sparkles className="h-3.5 w-3.5" />
                  <span>Upcoming Experiences</span>
                </div>
                <h1 className="text-3xl font-extrabold tracking-tight sm:text-4xl">
                  Discover &amp; book your next live event
                </h1>
                <p className="text-sm text-indigo-100/90 sm:text-base">
                  Filter by category, city, dates, or budget and lock in your
                  seats with instant confirmation.
                </p>
              </div>

              <div className="mt-6 grid grid-cols-1 gap-3 sm:grid-cols-3">
                <div className="flex items-center gap-3 rounded-2xl bg-white/10 p-4 backdrop-blur-sm">
                  <Calendar className="h-5 w-5 text-indigo-200" />
                  <div>
                    <p className="text-xs text-indigo-200">Upcoming Events</p>
                    <p className="text-xl font-bold">{events.length}</p>
                  </div>
                </div>
                <div className="flex items-center gap-3 rounded-2xl bg-white/10 p-4 backdrop-blur-sm">
                  <Users className="h-5 w-5 text-indigo-200" />
                  <div>
                    <p className="text-xs text-indigo-200">Available Seats</p>
                    <p className="text-xl font-bold">{totalSeats}</p>
                  </div>
                </div>
                <div className="flex items-center gap-3 rounded-2xl bg-white/10 p-4 backdrop-blur-sm">
                  <Ticket className="h-5 w-5 text-indigo-200" />
                  <div>
                    <p className="text-xs text-indigo-200">
                      Your Active Bookings
                    </p>
                    <p className="text-xl font-bold">{confirmedBookings}</p>
                  </div>
                </div>
              </div>
            </section>

            <SearchFilterBar
              filters={filters}
              onFilterChange={setFilters}
              onSearch={(f) => fetchUpcomingEvents(f)}
              onReset={() => {
                setFilters(INITIAL_FILTERS);
                fetchUpcomingEvents(INITIAL_FILTERS);
              }}
            />

            {loadingEvents ? (
              <div className="rounded-2xl border border-slate-200 bg-white p-12 text-center text-slate-500">
                Loading upcoming events...
              </div>
            ) : events.length === 0 ? (
              <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-12 text-center">
                <p className="text-lg font-semibold text-slate-800">
                  No matching upcoming events
                </p>
                <p className="mt-1 text-sm text-slate-500">
                  Try clearing or adjusting your search filters.
                </p>
              </div>
            ) : (
              <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
                {events.map((event) => (
                  <EventCard
                    key={event.id}
                    event={event}
                    onBookClick={setSelectedEvent}
                  />
                ))}
              </div>
            )}
          </>
        )}

        {activeTab === "bookings" && (
          <MyBookingsPage
            bookings={bookings}
            loading={loadingBookings}
            onCancelBooking={handleCancelBooking}
            onBrowseEvents={() => setActiveTab("events")}
          />
        )}

        {activeTab === "admin" && user.is_admin && (
          <AdminPanel
            events={adminEvents}
            includePast={includePastAdmin}
            onToggleIncludePast={(val) => {
              setIncludePastAdmin(val);
              fetchAdminEvents(val);
            }}
            onCreateEvent={handleCreateEvent}
            onUpdateEvent={handleUpdateEvent}
            onDeleteEvent={handleDeleteEvent}
            onAddSeats={handleAddSeats}
          />
        )}
      </main>

      {selectedEvent && (
        <BookingModal
          event={selectedEvent}
          onClose={() => setSelectedEvent(null)}
          onConfirm={handleConfirmBooking}
        />
      )}
    </div>
  );
}
