
import { useEffect, useState } from "react";
import axios from "axios";
import {
  ArrowRight,
  Search,
  MapPin,
  CalendarDays,
  Ticket,
  Menu,
  X,
  Sparkles,
  SlidersHorizontal,
} from "lucide-react";
import "./App.css";

const API = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api";

const categories = [
  "All Events",
  "Technology",
  "Music",
  "Business",
  "Sports",
  "Arts",
];

function App() {
  const [events, setEvents] = useState([]);
  const [activeCategory, setActiveCategory] = useState("All Events");
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [selectedEvent, setSelectedEvent] = useState(null);
  const [mobileMenu, setMobileMenu] = useState(false);
  const [authMode, setAuthMode] = useState(null);
  const [authForm, setAuthForm] = useState({
    username: "",
    email: "",
    password: "",
  });
  const [currentUser, setCurrentUser] = useState(null);
  const [authLoading, setAuthLoading] = useState(false);
  const [authError, setAuthError] = useState("");
  const [authMessage, setAuthMessage] = useState("");
  const [bookingTickets, setBookingTickets] = useState(1);
  const [bookingLoading, setBookingLoading] = useState(false);
  const [bookingError, setBookingError] = useState("");
  const [bookingMessage, setBookingMessage] = useState("");
  const [bookings, setBookings] = useState([]);
  const [bookingsOpen, setBookingsOpen] = useState(false);
  const [bookingsLoading, setBookingsLoading] = useState(false);
  const [bookingsError, setBookingsError] = useState("");
  const [adminOpen, setAdminOpen] = useState(false);
  const [adminLoading, setAdminLoading] = useState(false);
  const [adminError, setAdminError] = useState("");
  const [adminMessage, setAdminMessage] = useState("");

  const [eventForm, setEventForm] = useState({
    event_code: "",
    name: "",
    venue: "",
    category: "Technology",
    event_datetime: "",
    ticket_price: "",
    seats_available: "",
  });

  const [editingEvent, setEditingEvent] = useState(null);
  const [seatEvent, setSeatEvent] = useState(null);
  const [additionalSeats, setAdditionalSeats] = useState("");




  useEffect(() => {
    const controller = new AbortController();

    async function fetchEvents() {
      setLoading(true);
      setError("");

      try {
        const params = {};

        if (search.trim()) params.search = search.trim();
        if (activeCategory !== "All Events") {
          params.category = activeCategory;
        }

        const response = await axios.get(`${API}/events/`, {
          params,
          signal: controller.signal,
        });

        setEvents(response.data);
      } catch (err) {
        if (err.code !== "ERR_CANCELED") {
          setError(
            err.response?.data?.detail ||
            "Unable to load events. Check that the backend is running."
          );
        }
      } finally {
        if (!controller.signal.aborted) setLoading(false);
      }
    }

    const timeout = setTimeout(fetchEvents, 250);

    return () => {
      clearTimeout(timeout);
      controller.abort();
    };
  }, [search, activeCategory]);


  useEffect(() => {
    const token = localStorage.getItem("access_token");

    if (!token) return;

    axios
      .get(`${API}/auth/me`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      })
      .then((response) => {
        setCurrentUser(response.data);
      })
      .catch(() => {
        localStorage.removeItem("access_token");
        setCurrentUser(null);
      });
  }, []);
  const featuredEvent = events[0];
  const remainingEvents = events.slice(1);

  function formatDate(value) {
    return new Date(value).toLocaleDateString("en-IN", {
      day: "numeric",
      month: "short",
      year: "numeric",
    });
  }

  function formatPrice(value) {
    return new Intl.NumberFormat("en-IN", {
      style: "currency",
      currency: "INR",
      maximumFractionDigits: 0,
    }).format(value);
  }

  async function handleAuthSubmit(e) {
    e.preventDefault();

    setAuthLoading(true);
    setAuthError("");
    setAuthMessage("");

    try {
      if (authMode === "register") {
        await axios.post(`${API}/auth/register`, {
          username: authForm.username,
          email: authForm.email,
          password: authForm.password,
        });

        setAuthMode("login");
        setAuthForm({
          username: "",
          email: authForm.email,
          password: "",
        });

        setAuthMessage("Account created. You can now log in.");
        return;
      }

      const response = await axios.post(`${API}/auth/login`, {
        email: authForm.email,
        password: authForm.password,
      });

      const token = response.data.access_token;

      localStorage.setItem("access_token", token);

      const profileResponse = await axios.get(`${API}/auth/me`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      setCurrentUser(profileResponse.data);
      setAuthMode(null);
      setAuthForm({ username: "", email: "", password: "" });
    } catch (err) {
      setAuthError(
        err.response?.data?.detail || "Something went wrong. Please try again."
      );
    } finally {
      setAuthLoading(false);
    }
  }

  function handleLogout() {
    localStorage.removeItem("access_token");
    setCurrentUser(null);
    setAuthMode(null);
    setAuthForm({ username: "", email: "", password: "" });
  }
  async function handleBooking() {
    if (!currentUser) {
      setSelectedEvent(null);
      openAuth("login");
      return;
    }

    if (!selectedEvent || bookingTickets < 1) return;

    const token = localStorage.getItem("access_token");

    setBookingLoading(true);
    setBookingError("");
    setBookingMessage("");

    try {
      const response = await axios.post(
        `${API}/bookings/`,
        {
          event_id: selectedEvent.id,
          tickets: Number(bookingTickets),
        },
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      const updatedSeats =
        selectedEvent.seats_available - Number(bookingTickets);

      setSelectedEvent({
        ...selectedEvent,
        seats_available: updatedSeats,
      });

      setEvents((previousEvents) =>
        previousEvents.map((event) =>
          event.id === selectedEvent.id
            ? { ...event, seats_available: updatedSeats }
            : event
        )
      );

      setBookingMessage(
        `Booking successful! Booking ID: ${response.data.id}`
      );

      setBookingTickets(1);
    } catch (err) {
      setBookingError(
        err.response?.data?.detail || "Booking failed. Please try again."
      );
    } finally {
      setBookingLoading(false);
    }
  }

  async function loadMyBookings() {
    const token = localStorage.getItem("access_token");

    setBookingsLoading(true);
    setBookingsError("");

    try {
      const response = await axios.get(`${API}/bookings/my`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      setBookings(response.data);
    } catch (err) {
      setBookingsError(
        err.response?.data?.detail || "Unable to load your bookings."
      );
    } finally {
      setBookingsLoading(false);
    }
  }

  async function handleOpenBookings() {
    if (!currentUser) {
      openAuth("login");
      return;
    }

    setBookingsOpen(true);
    await loadMyBookings();
  }

  async function handleCancelBooking(bookingId) {
    const confirmed = window.confirm(
      "Are you sure you want to cancel this booking?"
    );

    if (!confirmed) return;

    const token = localStorage.getItem("access_token");

    try {
      await axios.post(
        `${API}/bookings/${bookingId}/cancel`,
        {},
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      await loadMyBookings();
    } catch (err) {
      setBookingsError(
        err.response?.data?.detail || "Unable to cancel this booking."
      );
    }
  }

  async function handleCreateEvent(e) {
    e.preventDefault();

    const token = localStorage.getItem("access_token");

    setAdminLoading(true);
    setAdminError("");
    setAdminMessage("");

    try {
      await axios.post(
        `${API}/events/`,
        {
          ...eventForm,
          ticket_price: Number(eventForm.ticket_price),
          seats_available: Number(eventForm.seats_available),
        },
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      setAdminMessage("Event created successfully!");

      setEventForm({
        event_code: "",
        name: "",
        venue: "",
        category: "Technology",
        event_datetime: "",
        ticket_price: "",
        seats_available: "",
      });

      setSearch("");
      setActiveCategory("All Events");
    } catch (err) {
      setAdminError(
        err.response?.data?.detail || "Unable to create event."
      );
    } finally {
      setAdminLoading(false);
    }
  }


  async function handleUpdateEvent(e) {
    e.preventDefault();

    const token = localStorage.getItem("access_token");

    try {
      await axios.put(
        `${API}/events/${editingEvent.id}`,
        {
          ...editingEvent,
          ticket_price: Number(editingEvent.ticket_price),
          seats_available: Number(editingEvent.seats_available),
        },
        {
          headers: { Authorization: `Bearer ${token}` },
        }
      );

      setEditingEvent(null);
      setAdminMessage("Event updated successfully!");

      await refreshEvents();
    } catch (err) {
      setAdminError(
        err.response?.data?.detail || "Unable to update event."
      );
    }
  }

  async function handleDeleteEvent(eventId) {
    if (!window.confirm("Are you sure you want to delete this event?")) {
      return;
    }

    const token = localStorage.getItem("access_token");

    try {
      await axios.delete(`${API}/events/${eventId}`, {
        headers: { Authorization: `Bearer ${token}` },
      });

      setAdminMessage("Event deleted successfully!");
      await refreshEvents();
    } catch (err) {
      setAdminError(
        err.response?.data?.detail || "Unable to delete event."
      );
    }
  }

  async function handleAddSeats(e) {
    e.preventDefault();

    const token = localStorage.getItem("access_token");

    try {
      await axios.post(
        `${API}/events/${seatEvent.id}/add-seats`,
        { seats: Number(additionalSeats) },
        {
          headers: { Authorization: `Bearer ${token}` },
        }
      );

      setSeatEvent(null);
      setAdditionalSeats("");
      setAdminMessage("Seats added successfully!");

      await refreshEvents();
    } catch (err) {
      setAdminError(
        err.response?.data?.detail || "Unable to add seats."
      );
    }
  }

  async function refreshEvents() {
    const params = {};

    if (search.trim()) params.search = search.trim();
    if (activeCategory !== "All Events") {
      params.category = activeCategory;
    }

    const response = await axios.get(`${API}/events/`, { params });
    setEvents(response.data);
  }

  function openAuth(mode) {
    setAuthMode(mode);
    setAuthError("");
    setAuthMessage("");
    setAuthForm({ username: "", email: "", password: "" });
  }

  return (
    <main className="app-shell">
      <nav className="navbar">
        <a href="#" className="brand">
          <span className="brand-icon">
            <Ticket size={19} />
          </span>
          <span>event<span className="brand-highlight">ora.</span></span>
        </a>

        <div className={`nav-links ${mobileMenu ? "nav-open" : ""}`}>
          <a href="#discover" onClick={() => setMobileMenu(false)}>Discover</a>
          <a href="#categories" onClick={() => setMobileMenu(false)}>Categories</a>
          <a href="#about" onClick={() => setMobileMenu(false)}>About</a>
        </div>

        <div className="nav-actions">
          {currentUser ? (
            <>
              <span className="nav-user">
                Hi, {currentUser.username}
              </span>

              {String(currentUser.role).toUpperCase() === "ADMIN" && (
                <button
                  className="nav-login"
                  onClick={() => {
                    setAdminOpen(true);
                    setAdminError("");
                    setAdminMessage("");
                  }}
                >
                  Admin Panel
                </button>
              )}

              <button className="nav-login" onClick={handleOpenBookings}>
                My Bookings
              </button>

              <button className="nav-login" onClick={handleLogout}>
                Log out
              </button>
            </>
          ) : (
            <>
              <button className="nav-login" onClick={() => openAuth("login")}>
                Log in
              </button>
              <button className="nav-signup" onClick={() => openAuth("register")}>
                Get started <ArrowRight size={16} />
              </button>
            </>
          )}
        </div>

        <button
          className="mobile-menu-button"
          onClick={() => setMobileMenu(!mobileMenu)}
          aria-label="Toggle navigation"
        >
          {mobileMenu ? <X /> : <Menu />}
        </button>
      </nav>

      <section className="hero-section">
        <div className="hero-copy">
          <div className="eyebrow">
            <Sparkles size={14} />
            EXPERIENCES WORTH REMEMBERING
          </div>

          <h1>
            Make room
            <br />
            for <span>something</span>
            <br />
            unforgettable<span className="orange-dot">.</span>
          </h1>

          <p className="hero-description">
            Discover the events, people and experiences
            that make life a little less ordinary.
          </p>

          <a href="#discover" className="hero-button">
            Explore events <ArrowRight size={18} />
          </a>

          <div className="hero-note">
            <span className="hero-note-line" />
            YOUR NEXT GREAT MEMORY STARTS HERE
          </div>
        </div>

        <div className="hero-visual">
          <div className="hero-orbit orbit-one" />
          <div className="hero-orbit orbit-two" />
          <div className="hero-art">
            <span className="hero-art-top">LIVE MORE.</span>
            <span className="hero-art-main">FEEL<br />EVERYTHING.</span>
            <span className="hero-art-bottom">BE THERE.</span>
          </div>
          <div className="hero-sticker">
            <span>✳</span>
            GOOD TIMES<br />AHEAD
          </div>
          <div className="hero-index">01 / 04</div>
        </div>

        <div className="hero-bottom">
          <span>FIND YOUR PEOPLE. FIND YOUR PLACE.</span>
          <span>SCROLL TO EXPLORE ↓</span>
        </div>
      </section>

      <section className="discover-section" id="discover">
        <div className="section-heading">
          <div>
            <div className="section-kicker">THE GOOD STUFF</div>
            <h2>Find your <span>next thing.</span></h2>
            <p>Curated experiences. Real moments. All in one place.</p>
          </div>

          <div className="event-count">
            <span>{events.length.toString().padStart(2, "0")}</span>
            <small>EVENTS FOUND</small>
          </div>
        </div>

        <div className="search-panel">
          <div className="search-input-wrap">
            <Search size={20} />
            <input
              type="text"
              placeholder="Search events, venues..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
            {search && (
              <button className="clear-search" onClick={() => setSearch("")}>
                <X size={17} />
              </button>
            )}
          </div>
          <button className="filter-button" onClick={() => setActiveCategory("All Events")}>
            <SlidersHorizontal size={17} />
            Reset filters
          </button>
        </div>

        <div className="category-list" id="categories">
          {categories.map((category) => (
            <button
              key={category}
              className={`category-chip ${activeCategory === category ? "active" : ""
                }`}
              onClick={() => setActiveCategory(category)}
            >
              {category}
            </button>
          ))}
        </div>

        {error && <div className="error-message">{error}</div>}

        {loading ? (
          <div className="loading-state">
            <div className="loader" />
            <p>Finding experiences for you...</p>
          </div>
        ) : events.length === 0 ? (
          <div className="empty-state">
            <Ticket size={36} />
            <h3>No events found.</h3>
            <p>Try another search or select a different category.</p>
            <button onClick={() => {
              setSearch("");
              setActiveCategory("All Events");
            }}>
              Clear filters
            </button>
          </div>
        ) : (
          <>
            {featuredEvent && (
              <div className="featured-event">
                <div className="featured-label">
                  <Sparkles size={14} /> FEATURED DISCOVERY
                </div>
                <div className="featured-content">
                  <span className="featured-category">
                    {featuredEvent.category}
                  </span>
                  <h3>{featuredEvent.name}</h3>
                  <div className="featured-meta">
                    <span><CalendarDays size={16} /> {formatDate(featuredEvent.event_datetime)}</span>
                    <span><MapPin size={16} /> {featuredEvent.venue}</span>
                  </div>
                  <button
                    className="featured-button"
                    onClick={() => setSelectedEvent(featuredEvent)}
                  >
                    Explore event <ArrowRight size={17} />
                  </button>
                </div>
                <div className="featured-number">01</div>
              </div>
            )}

            <div className="events-grid">
              {remainingEvents.map((event, index) => (
                <article className="event-card" key={event.id}>
                  <div className={`event-card-art art-${index % 4}`}>
                    <span className="card-category">{event.category}</span>
                    <span className="card-number">
                      {(index + 2).toString().padStart(2, "0")}
                    </span>
                    <span className="card-art-word">
                      {event.category?.toUpperCase()}
                    </span>
                  </div>

                  <div className="event-card-content">
                    <div className="event-card-date">
                      <CalendarDays size={14} />
                      {formatDate(event.event_datetime)}
                    </div>
                    <h3>{event.name}</h3>
                    <div className="event-card-venue">
                      <MapPin size={14} /> {event.venue}
                    </div>
                    <div className="event-card-footer">
                      <div>
                        <small>STARTING FROM</small>
                        <strong>{formatPrice(event.ticket_price)}</strong>
                      </div>
                      <button
                        className="card-arrow"
                        onClick={() => setSelectedEvent(event)}
                        aria-label={`View ${event.name}`}
                      >
                        <ArrowRight size={19} />
                      </button>
                    </div>
                  </div>
                </article>
              ))}
            </div>
          </>
        )}
      </section>

      <section className="bottom-cta" id="about">
        <div>
          <span className="section-kicker">DON'T JUST HEAR ABOUT IT</span>
          <h2>Be part of<br />the <span>moment.</span></h2>
        </div>
        <a href="#discover">Find your next event <ArrowRight size={18} /></a>
      </section>

      <footer className="footer">
        <a href="#" className="brand">
          <span className="brand-icon"><Ticket size={18} /></span>
          <span>event<span className="brand-highlight">ora.</span></span>
        </a>
        <p>Made for the moments that matter.</p>
        <span>© 2026 EVENTORA</span>
      </footer>
      {bookingsOpen && (
        <div
          className="modal-backdrop"
          onClick={() => setBookingsOpen(false)}
        >
          <div
            className="event-modal bookings-modal"
            onClick={(e) => e.stopPropagation()}
          >
            <button
              className="modal-close"
              onClick={() => setBookingsOpen(false)}
            >
              <X size={20} />
            </button>

            <div className="section-kicker">YOUR EXPERIENCES</div>
            <h2>My Bookings.</h2>
            <p className="auth-subtitle">
              All your event reservations in one place.
            </p>

            {bookingsLoading ? (
              <div className="loading-state">
                <div className="loader" />
                <p>Loading your bookings...</p>
              </div>
            ) : bookingsError ? (
              <div className="auth-error">{bookingsError}</div>
            ) : bookings.length === 0 ? (
              <div className="empty-state">
                <Ticket size={32} />
                <h3>No bookings yet.</h3>
                <p>Your confirmed bookings will appear here.</p>
              </div>
            ) : (
              <div className="bookings-list">
                {bookings.map((booking) => (
                  <div className="booking-item" key={booking.id}>
                    <div className="booking-item-header">
                      <span>BOOKING #{booking.id}</span>
                      <span
                        className={`booking-status ${booking.status?.toLowerCase() === "confirmed"
                          ? "status-confirmed"
                          : "status-cancelled"
                          }`}
                      >
                        {booking.status}
                      </span>
                    </div>

                    <h3>Event #{booking.event_id}</h3>

                    <div className="booking-details">
                      <span>Tickets: {booking.tickets}</span>
                      <span>
                        Total: {formatPrice(booking.total_price)}
                      </span>
                      <span>
                        Booked: {formatDate(booking.booking_datetime)}
                      </span>
                    </div>

                    {booking.status?.toLowerCase() === "confirmed" && (
                      <button
                        className="cancel-booking-button"
                        onClick={() => handleCancelBooking(booking.id)}
                      >
                        Cancel booking
                      </button>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}


      {adminOpen && currentUser?.role?.toUpperCase() === "ADMIN" && (
        <div
          className="modal-backdrop"
          onClick={() => setAdminOpen(false)}
        >
          <div
            className="event-modal admin-modal"
            onClick={(e) => e.stopPropagation()}
          >
            <button
              className="modal-close"
              onClick={() => setAdminOpen(false)}
            >
              <X size={20} />
            </button>

            <div className="section-kicker">ADMINISTRATION</div>
            <h2>Create Event.</h2>
            <p className="auth-subtitle">
              Add a new event to Eventora.
            </p>

            <form onSubmit={handleCreateEvent} className="auth-form">
              {[
                ["event_code", "Event Code", "EVT-001"],
                ["name", "Event Name", "Tech Conference"],
                ["venue", "Venue", "Indore Convention Centre"],
                ["event_datetime", "Event Date & Time", ""],
                ["ticket_price", "Ticket Price (₹)", "499"],
                ["seats_available", "Available Seats", "100"],
              ].map(([field, label, placeholder]) => (
                <label key={field}>
                  {label}
                  <input
                    type={
                      field === "event_datetime"
                        ? "datetime-local"
                        : field === "ticket_price" ||
                          field === "seats_available"
                          ? "number"
                          : "text"
                    }
                    required
                    min={
                      field === "ticket_price" ||
                        field === "seats_available"
                        ? "0"
                        : undefined
                    }
                    step={field === "ticket_price" ? "0.01" : undefined}
                    placeholder={placeholder}
                    value={eventForm[field]}
                    onChange={(e) =>
                      setEventForm({
                        ...eventForm,
                        [field]: e.target.value,
                      })
                    }
                  />
                </label>
              ))}

              <label>
                Category
                <select
                  value={eventForm.category}
                  onChange={(e) =>
                    setEventForm({
                      ...eventForm,
                      category: e.target.value,
                    })
                  }
                >
                  {["Technology", "Music", "Business", "Sports", "Arts"].map(
                    (category) => (
                      <option key={category} value={category}>
                        {category}
                      </option>
                    )
                  )}
                </select>
              </label>

              {adminError && (
                <div className="auth-error">{adminError}</div>
              )}

              {adminMessage && (
                <div className="auth-success">{adminMessage}</div>
              )}

              <button
                type="submit"
                className="featured-button auth-submit"
                disabled={adminLoading}
              >
                {adminLoading ? "Creating..." : "Create Event"}
                <ArrowRight size={17} />
              </button>
            </form>

            <div className="admin-event-list">
              <h3>Manage Existing Events</h3>

              {events.map((event) => (
                <div className="admin-event-item" key={event.id}>
                  <div>
                    <strong>{event.name}</strong>
                    <p>{event.event_code} · {event.seats_available} seats</p>
                  </div>

                  <div className="admin-event-actions">
                    <button onClick={() => setEditingEvent({ ...event })}>
                      Edit
                    </button>

                    <button onClick={() => {
                      setSeatEvent(event);
                      setAdditionalSeats("");
                    }}>
                      Add Seats
                    </button>

                    <button onClick={() => handleDeleteEvent(event.id)}>
                      Delete
                    </button>
                  </div>
                </div>
              ))}
            </div>
            {editingEvent && (
              <form onSubmit={handleUpdateEvent} className="auth-form admin-action-form">
                <h3>Edit Event: {editingEvent.name}</h3>

                {[
                  ["event_code", "Event Code"],
                  ["name", "Event Name"],
                  ["venue", "Venue"],
                  ["ticket_price", "Ticket Price"],
                  ["seats_available", "Available Seats"],
                ].map(([field, label]) => (
                  <label key={field}>
                    {label}
                    <input
                      type={field === "ticket_price" || field === "seats_available" ? "number" : "text"}
                      required
                      value={editingEvent[field] ?? ""}
                      onChange={(e) =>
                        setEditingEvent({
                          ...editingEvent,
                          [field]: e.target.value,
                        })
                      }
                    />
                  </label>
                ))}

                <label>
                  Event Date & Time
                  <input
                    type="datetime-local"
                    required
                    value={editingEvent.event_datetime?.slice(0, 16) || ""}
                    onChange={(e) =>
                      setEditingEvent({
                        ...editingEvent,
                        event_datetime: e.target.value,
                      })
                    }
                  />
                </label>

                <label>
                  Category
                  <select
                    value={editingEvent.category}
                    onChange={(e) =>
                      setEditingEvent({
                        ...editingEvent,
                        category: e.target.value,
                      })
                    }
                  >
                    {["Technology", "Music", "Business", "Sports", "Arts"].map((category) => (
                      <option key={category} value={category}>{category}</option>
                    ))}
                  </select>
                </label>

                <button type="submit" className="featured-button">
                  Save Changes
                </button>

                <button type="button" className="nav-login" onClick={() => setEditingEvent(null)}>
                  Cancel
                </button>
              </form>
            )}

            {seatEvent && (
              <form onSubmit={handleAddSeats} className="auth-form admin-action-form">
                <h3>Add Seats: {seatEvent.name}</h3>

                <p>Currently available: {seatEvent.seats_available}</p>

                <label>
                  Additional Seats
                  <input
                    type="number"
                    min="1"
                    required
                    value={additionalSeats}
                    onChange={(e) => setAdditionalSeats(e.target.value)}
                    placeholder="Enter number of seats"
                  />
                </label>

                <button type="submit" className="featured-button">
                  Add Seats
                </button>

                <button
                  type="button"
                  className="nav-login"
                  onClick={() => setSeatEvent(null)}
                >
                  Cancel
                </button>
              </form>
            )}
          </div>
        </div>
      )}


      {authMode && (
        <div
          className="modal-backdrop"
          onClick={() => setAuthMode(null)}
        >
          <div
            className="event-modal auth-modal"
            onClick={(e) => e.stopPropagation()}
          >
            <button
              className="modal-close"
              onClick={() => setAuthMode(null)}
            >
              <X size={20} />
            </button>

            <div className="section-kicker">WELCOME TO EVENTORA</div>

            <h2>
              {authMode === "login"
                ? "Good to see you."
                : "Find your next thing."}
            </h2>

            <p className="auth-subtitle">
              {authMode === "login"
                ? "Log in to continue discovering experiences."
                : "Create an account and start exploring."}
            </p>

            <form onSubmit={handleAuthSubmit} className="auth-form">
              {authMode === "register" && (
                <label>
                  Username
                  <input
                    type="text"
                    required
                    minLength={3}
                    maxLength={50}
                    placeholder="Your name"
                    value={authForm.username}
                    onChange={(e) =>
                      setAuthForm({
                        ...authForm,
                        username: e.target.value,
                      })
                    }
                  />
                </label>
              )}

              <label>
                Email address
                <input
                  type="email"
                  required
                  placeholder="you@example.com"
                  value={authForm.email}
                  onChange={(e) =>
                    setAuthForm({
                      ...authForm,
                      email: e.target.value,
                    })
                  }
                />
              </label>

              <label>
                Password
                <input
                  type="password"
                  required
                  minLength={authMode === "register" ? 8 : undefined}
                  maxLength={authMode === "register" ? 128 : undefined}
                  placeholder="Enter your password"
                  value={authForm.password}
                  onChange={(e) =>
                    setAuthForm({
                      ...authForm,
                      password: e.target.value,
                    })
                  }
                />
              </label>

              {authError && (
                <div className="auth-error">{authError}</div>
              )}

              {authMessage && (
                <div className="auth-success">{authMessage}</div>
              )}

              <button
                type="submit"
                className="featured-button auth-submit"
                disabled={authLoading}
              >
                {authLoading
                  ? "Please wait..."
                  : authMode === "login"
                    ? "Log in"
                    : "Create account"}
                <ArrowRight size={17} />
              </button>
            </form>

            <p className="auth-switch">
              {authMode === "login"
                ? "New to Eventora?"
                : "Already have an account?"}

              <button
                onClick={() => {
                  setAuthMode(authMode === "login" ? "register" : "login");
                  setAuthError("");
                  setAuthMessage("");
                }}
              >
                {authMode === "login" ? "Create account" : "Log in"}
              </button>
            </p>
          </div>
        </div>
      )}


      {selectedEvent && (
        <div className="modal-backdrop" onClick={() => setSelectedEvent(null)}>
          <div className="event-modal" onClick={(e) => e.stopPropagation()}>
            <button
              className="modal-close"
              onClick={() => setSelectedEvent(null)}
            >
              <X size={20} />
            </button>
            <span className="section-kicker">{selectedEvent.category}</span>
            <h2>{selectedEvent.name}</h2>
            <p className="modal-meta">
              <CalendarDays size={16} /> {formatDate(selectedEvent.event_datetime)}
            </p>
            <p className="modal-meta">
              <MapPin size={16} /> {selectedEvent.venue}
            </p>
            <div className="modal-price">
              <small>TICKET PRICE</small>
              <strong>{formatPrice(selectedEvent.ticket_price)}</strong>
            </div>
            <div className="modal-seats">
              {selectedEvent.seats_available} seats currently available
            </div>

            <label className="booking-quantity">
              Number of tickets
              <input
                type="number"
                min="1"
                max={selectedEvent.seats_available}
                value={bookingTickets}
                onChange={(e) =>
                  setBookingTickets(
                    Math.max(1, Math.min(
                      Number(e.target.value) || 1,
                      selectedEvent.seats_available
                    ))
                  )
                }
                disabled={selectedEvent.seats_available < 1}
              />
            </label>

            <div className="modal-price">
              <small>TOTAL PRICE</small>
              <strong>
                {formatPrice(selectedEvent.ticket_price * bookingTickets)}
              </strong>
            </div>

            {bookingError && (
              <div className="auth-error">{bookingError}</div>
            )}

            {bookingMessage && (
              <div className="auth-success">{bookingMessage}</div>
            )}

            <button
              className="featured-button modal-book-button"
              onClick={handleBooking}
              disabled={
                bookingLoading ||
                selectedEvent.seats_available < 1 ||
                bookingTickets < 1
              }
            >
              {bookingLoading
                ? "Booking..."
                : selectedEvent.seats_available < 1
                  ? "Sold out"
                  : "Book tickets"}
              <ArrowRight size={17} />
            </button>

          </div>
        </div>
      )}
    </main>
  );
}

export default App;
