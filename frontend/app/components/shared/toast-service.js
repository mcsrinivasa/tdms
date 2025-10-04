import { store } from '../../store.js';
import { LitElement, html, css } from '../../vendor/lit/index.js';

class TdmsToastHost extends LitElement {
  static styles = css`
    :host {
      position: fixed;
      inset: 0;
      pointer-events: none;
    }
    .container {
      position: fixed;
      top: 1.2rem;
      right: 1.2rem;
      display: flex;
      flex-direction: column;
      gap: 0.5rem;
      z-index: 10000;
    }
    .toast {
      pointer-events: all;
      min-width: 220px;
      background: #111827;
      color: #f8fafc;
      padding: 0.75rem 1.25rem;
      border-radius: 8px;
      box-shadow: 0 10px 25px rgba(15, 23, 42, 0.25);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 1rem;
    }
    .toast.success {
      background: #0f766e;
    }
    .toast.error {
      background: #b91c1c;
    }
  `;

  constructor() {
    super();
    this.notifications = [];
  }

  connectedCallback() {
    super.connectedCallback();
    this.unsubscribe = (event) => {
      this.notifications = event.detail.notifications;
      this.requestUpdate();
    };
    store.addEventListener('change', this.unsubscribe);
  }

  disconnectedCallback() {
    store.removeEventListener('change', this.unsubscribe);
    super.disconnectedCallback();
  }

  dismiss(id) {
    store.dismissNotification(id);
  }

  render() {
    if (!this.notifications.length) return null;
    return html`
      <div class="container">
        ${this.notifications.map(
          (note) => html`
            <div class="toast ${note.variant}">
              <span>${note.message}</span>
              <sl-button size="small" variant="text" @click=${() => this.dismiss(note.id)}>Close</sl-button>
            </div>
          `
        )}
      </div>
    `;
  }
}

customElements.define('tdms-toast-host', TdmsToastHost);




