
import './App.css';

function App() {
  return (
    <div className="landing-root">
      {/* Hero Section with Parallax */}
      <section className="parallax hero-section">
        <div className="overlay">
          <h1>BANK-BOT</h1>
          <p>Next-level banking, powered by AI.</p>
          <a href="#features" className="cta-btn">Get Started</a>
        </div>
      </section>

      {/* Features Section */}
      <section className="features-section" id="features">
        <h2>Why Choose BANK-BOT?</h2>
        <div className="features-grid">
          <div className="feature-card">
            <h3>AI-Powered Insights</h3>
            <p>Get personalized financial advice and analytics.</p>
          </div>
          <div className="feature-card">
            <h3>Secure & Reliable</h3>
            <p>Bank-grade security for your peace of mind.</p>
          </div>
          <div className="feature-card">
            <h3>24/7 Support</h3>
            <p>Always-on assistance for all your banking needs.</p>
          </div>
        </div>
      </section>

      {/* Parallax Call to Action */}
      <section className="parallax cta-section">
        <div className="overlay">
          <h2>Ready to experience the future of banking?</h2>
          <a href="#" className="cta-btn">Join Now</a>
        </div>
      </section>

      <footer>
        <p>© 2025 BANK-BOT. All rights reserved.</p>
      </footer>
    </div>
  );
}

export default App;
