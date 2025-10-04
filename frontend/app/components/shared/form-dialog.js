import { LitElement, html } from '../../vendor/lit/index.js';

class TdmsFormDialog extends LitElement {
  static properties = {
    label: { type: String },
    submitLabel: { type: String },
    open: { type: Boolean }
  };

  constructor() {
    super();
    this.label = 'Form';
    this.submitLabel = 'Save';
    this.open = false;
  }

  firstUpdated() {
    this.drawer = this.renderRoot.querySelector('sl-drawer');
    this.drawer.addEventListener('sl-request-close', (event) => {
      if (event.detail.source === 'overlay') {
        this.hide();
      }
    });
  }

  show() {
    this.drawer?.show();
  }

  hide() {
    this.drawer?.hide();
  }

  handleSubmit(event) {
    event.preventDefault();
    const form = this.renderRoot.querySelector('form');
    const data = Object.fromEntries(new FormData(form).entries());
    this.dispatchEvent(new CustomEvent('tdms-submit', { detail: data }));
    this.hide();
    form.reset();
  }

  render() {
    return html`
      <sl-drawer label="${this.label}" placement="end">
        <form class="form" @submit=${(event) => this.handleSubmit(event)}>
          <slot></slot>
          <div style="display:flex; justify-content:flex-end; gap:0.5rem; margin-top:1.5rem;">
            <sl-button variant="text" type="button" @click=${() => this.hide()}>Cancel</sl-button>
            <sl-button type="submit" variant="primary">${this.submitLabel}</sl-button>
          </div>
        </form>
      </sl-drawer>
    `;
  }
}

customElements.define('tdms-form-dialog', TdmsFormDialog);




