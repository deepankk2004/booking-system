import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import EventCard from "../components/EventCard";
import MyBookingsPage from "../components/MyBookingsPage";
import BookingModal from "../components/BookingModal";

describe("EventCard", () => {
  const futureDate = new Date(Date.now() + 86400000 * 5).toISOString();
  const pastDate = new Date(Date.now() - 86400000).toISOString();

  it("enables Book Tickets button for upcoming event with seats", () => {
    const onBook = vi.fn();
    render(
      <EventCard
        event={{
          id: 1,
          event_code: "CON-1",
          name: "Live Concert",
          venue: "Mumbai Arena",
          category: "concert",
          date_time: futureDate,
          ticket_price: "1500.00",
          seats_available: 25,
        }}
        onBookClick={onBook}
      />
    );

    const btn = screen.getByRole("button", { name: /Book Tickets/i });
    expect(btn).toBeEnabled();
    fireEvent.click(btn);
    expect(onBook).toHaveBeenCalledTimes(1);
  });

  it("disables button when event is sold out", () => {
    render(
      <EventCard
        event={{
          id: 2,
          event_code: "CON-2",
          name: "Sold Out Show",
          venue: "Mumbai Arena",
          category: "concert",
          date_time: futureDate,
          ticket_price: "1500.00",
          seats_available: 0,
        }}
        onBookClick={vi.fn()}
      />
    );

    const btn = screen.getByRole("button", { name: /Sold Out/i });
    expect(btn).toBeDisabled();
  });

  it("disables button when event has already started", () => {
    render(
      <EventCard
        event={{
          id: 3,
          event_code: "PAST-1",
          name: "Past Event",
          venue: "Old Hall",
          category: "theatre",
          date_time: pastDate,
          ticket_price: "800.00",
          seats_available: 10,
        }}
        onBookClick={vi.fn()}
      />
    );

    const btn = screen.getByRole("button", { name: /Event Started/i });
    expect(btn).toBeDisabled();
  });
});

describe("BookingModal", () => {
  it("calculates total price as tickets change and submits selection", async () => {
    const onConfirm = vi.fn().mockResolvedValue({});
    render(
      <BookingModal
        event={{
          id: 1,
          event_code: "TEC-1",
          name: "Tech Summit",
          venue: "Bengaluru",
          category: "conference",
          date_time: new Date(Date.now() + 86400000).toISOString(),
          ticket_price: "1000.00",
          seats_available: 5,
        }}
        onClose={vi.fn()}
        onConfirm={onConfirm}
      />
    );

    const input = screen.getByRole("spinbutton");
    fireEvent.change(input, { target: { value: "3" } });
    expect(screen.getByText(/3,000/)).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /Confirm Booking/i }));
    await waitFor(() => expect(onConfirm).toHaveBeenCalledWith(1, 3));
  });
});

describe("MyBookingsPage", () => {
  it("shows Cancel button only for cancellable confirmed bookings", async () => {
    const onCancel = vi.fn().mockResolvedValue({});
    render(
      <MyBookingsPage
        loading={false}
        onCancelBooking={onCancel}
        onBrowseEvents={vi.fn()}
        bookings={[
          {
            id: 10,
            tickets: 2,
            total_price: "2000.00",
            booked_at: new Date().toISOString(),
            status: "confirmed",
            can_cancel: true,
            event: {
              id: 1,
              event_code: "CON-1",
              name: "Upcoming Concert",
              venue: "Delhi",
              date_time: new Date(Date.now() + 86400000).toISOString(),
            },
          },
          {
            id: 11,
            tickets: 1,
            total_price: "1000.00",
            booked_at: new Date().toISOString(),
            status: "cancelled",
            can_cancel: false,
            event: {
              id: 2,
              event_code: "SPT-1",
              name: "Cancelled Match",
              venue: "Mumbai",
              date_time: new Date(Date.now() + 86400000).toISOString(),
            },
          },
        ]}
      />
    );

    const cancelButtons = screen.getAllByRole("button", {
      name: /Cancel Booking/i,
    });
    expect(cancelButtons).toHaveLength(1);
    fireEvent.click(cancelButtons[0]);
    await waitFor(() => expect(onCancel).toHaveBeenCalledWith(10));
  });
});
