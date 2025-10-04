import { LitElement, html, css } from '/vendor/lit/index.js';
import './components/shared/spinner.js';
import './components/shared/toast-service.js';
import './components/shared/data-grid.js';
import './components/shared/form-dialog.js';
import './components/hierarchy/hierarchy-view.js';
import './components/planning/planning-board.js';
import './components/templates/template-manager.js';
import './components/usage/usage-models.js';
import './components/acceleration/acceleration-panel.js';
import './components/reliability/reliability-dashboard.js';
import './components/analytics/analytics-board.js';

const VIEWS = [
  { id: 'dashboard', label: 'Dashboard' },
  { id: 'hierarchy', label: 'Hierarchy' },
  { id: 'planning', label: 'Planning' },
  { id: 'templates', label: 'Templates' },
  { id: 'acceleration', label: 'Acceleration' },
  { id: 'usage', label: 'Usage Models' },
  { id: 'reliability', label: 'Reliability' },
  { id: 'analytics', label: 'Analytics' }
];

class TdmsApp extends LitElement {
  static properties = {
    view: { type: String }
  };

  static styles = css`
    :host {
      display: flex;
      height: 100vh;
      background: var(--tdms-bg);
    }
    .shell {
      display: grid;
      grid-template-columns: 240px 1fr;
      width: 100%;
    }
    nav {
      background: rgba(15, 23, 42, 0.85);
      color: #e2e8f0;
      padding: 1.5rem 1rem;
      display: flex;
      flex-direction: column;
      gap: 1.5rem;
    }
    nav h1 {
      font-size: 1.35rem;
      display: flex;
      align-items: center;
      gap: 0.5rem;
      margin: 0;
    }
    nav button {
      appearance: none;
      background: transparent;
      border: none;
      color: inherit;
      text-align: left;
      padding: 0.65rem 0.85rem;
      border-radius: 8px;
      font-size: 0.95rem;
      cursor: pointer;
      transition: background 0.2s ease;
    }
    nav button.active {
      background: rgba(37, 99, 235, 0.28);
    }
    nav button:hover {
      background: rgba(148, 163, 184, 0.18);
    }
    main {
      background: linear-gradient(180deg, #f8fafc 0%, #eef2ff 120%);
      padding: 2rem;
      overflow: auto;
    }
  `;

  constructor() {
    super();
    this.view = 'dashboard';
  }

  connectedCallback() {
    super.connectedCallback();
    const hash = window.location.hash.replace('#', '');
    if (VIEWS.some((view) => view.id === hash)) {
      this.view = hash;
    }
    window.addEventListener('hashchange', () => {
      const newHash = window.location.hash.replace('#', '');
      if (VIEWS.some((view) => view.id === newHash)) {
        this.view = newHash;
      }
    });
  }

  navigate(viewId) {
    this.view = viewId;
    window.location.hash = viewId;
  }

  renderView() {
    switch (this.view) {
      case 'hierarchy':
        return html`<tdms-hierarchy-view></tdms-hierarchy-view>`;
      case 'planning':
        return html`<tdms-planning-board></tdms-planning-board>`;
      case 'templates':
        return html`<tdms-template-manager></tdms-template-manager>`;
      case 'acceleration':
        return html`<tdms-acceleration-panel></tdms-acceleration-panel>`;
      case 'usage':
        return html`<tdms-usage-models></tdms-usage-models>`;
      case 'reliability':
        return html`<tdms-reliability-dashboard></tdms-reliability-dashboard>`;
      case 'analytics':
        return html`<tdms-analytics-board></tdms-analytics-board>`;
      default:
        return html`
          <section class="workspace">
            <h2>Platform Overview</h2>
            <p>Welcome to the TDMS platform. Use the navigation to manage hierarchy, planning, templates, acceleration models, usage distributions, reliability analytics, and dashboards.</p>
            <div class="split three">
              <sl-card>
                <strong>1. Configure Hierarchy</strong>
                <p>Define groups, programs, subsystems, and components to organise your reliability programme.</p>
              </sl-card>
              <sl-card>
                <strong>2. Plan & Measure</strong>
                <p>Create phases and test plans, allocate devices, and ingest measurement data with automated validation.</p>
              </sl-card>
              <sl-card>
                <strong>3. Analyse & Optimise</strong>
                <p>Compute acceleration factors, fit reliability models, run Monte Carlo simulations, and visualise KPIs.</p>
              </sl-card>
            </div>
          </section>
        `;
    }
  }

  renderNav() {
    return html`
      <nav>
        <h1>
          <img src="./assets/logo.svg" alt="TDMS logo" width="32" height="32" />
          TDMS
        </h1>
        <div style="display:flex; flex-direction:column; gap:0.4rem;">
          ${VIEWS.map((view) => html`
            <button
              class=${this.view === view.id ? 'active' : ''}
              @click=${() => this.navigate(view.id)}
            >
              ${view.label}
            </button>
          `)}
        </div>
      </nav>
    `;
  }

  render() {
    return html`
      <div class="shell">
        ${this.renderNav()}
        <main>
          ${this.renderView()}
          <tdms-toast-host></tdms-toast-host>
        </main>
      </div>
    `;
  }
}

customElements.define('tdms-app', TdmsApp);




