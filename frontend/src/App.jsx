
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
          <button className="nav-login" onClick={() => alert("Login will be connected in Phase 2.")}>
            Log in
          </button>
          <button className="nav-signup" onClick={() => alert("Registration will be connected in Phase 2.")}>
            Get started <ArrowRight size={16} />
          </button>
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
              className={`category-chip ${
                activeCategory === category ? "active" : ""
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
            <button
              className="featured-button modal-book-button"
              onClick={() => alert("Booking will be connected in Phase 2.")}
              disabled={selectedEvent.seats_available < 1}
            >
              {selectedEvent.seats_available < 1 ? "Sold out" : "Book tickets"}
              <ArrowRight size={17} />
            </button>
          </div>
        </div>
      )}
    </main>
  );
}

export default App;
