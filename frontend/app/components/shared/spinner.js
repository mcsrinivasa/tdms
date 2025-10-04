import { LitElement, html, css } from '../../vendor/lit/index.js';

class TdmsSpinner extends LitElement {
  static styles = css`
    :host {
      display: inline-flex;
      align-items: center;
      justify-content: center;
    }
    .spinner {
      width: var(--tdms-spinner-size, 28px);
      height: var(--tdms-spinner-size, 28px);
      border-radius: 50%;
      border: 3px solid rgba(37, 99, 235, 0.25);
      border-top-color: var(--tdms-accent, #2563eb);
      animation: spin 0.9s linear infinite;
    }
    @keyframes spin {
      to {
        transform: rotate(360deg);
      }
    }
  `;

  render() {
    return html`<div class="spinner" role="progressbar" aria-label="Loading"></div>`;
  }
}

customElements.define('tdms-spinner', TdmsSpinner);




