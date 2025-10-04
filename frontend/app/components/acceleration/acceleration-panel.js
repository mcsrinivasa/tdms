import { LitElement, html, css } from '../../vendor/lit/index.js';
import { api } from '../../api.js';
import '../shared/spinner.js';
import { store } from '../../store.js';

class TdmsAccelerationPanel extends LitElement {
  static properties = {
    models: { type: Array },
    result: { type: Object },
    loading: { type: Boolean }
  };

  static styles = css`
    :host {
      display: block;
    }
    form {
      display: grid;
      gap: 0.75rem;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    }
    sl-card::part(base) {
      border-radius: var(--tdms-radius);
    }
  `;

  constructor() {
    super();
    this.models = [];
    this.loading = true;
  }

  connectedCallback() {
    super.connectedCallback();
    this.loadModels();
  }

  async loadModels() {
    try {
      this.models = await api.get('/accel/models');
    } catch (error) {
      store.pushNotification(`Unable to load acceleration models: ${error.message}`, 'error');
    } finally {
      this.loading = false;
    }
  }

  async compute(event) {
    event.preventDefault();
    const form = event.target;
    const modelType = form.model_type.value;
    const params = Array.from(form.querySelectorAll('[data-param]'))
      .filter((input) => input.value !== '')
      .map((input) => ({ name: input.name, value: Number(input.value) || input.value }));
    try {
      this.result = await api.post('/accel/compute', {
        model_type: modelType,
        parameters: params
      });
      store.pushNotification('Acceleration factor computed', 'success');
    } catch (error) {
      store.pushNotification(`Computation failed: ${error.message}`, 'error');
    }
  }

  render() {
    return html`
      <sl-card>
        <div slot="header" class="toolbar">
          <h3>Acceleration Calculator</h3>
        </div>
        ${this.loading
          ? html`<tdms-spinner></tdms-spinner>`
          : html`
              <form @submit=${(event) => this.compute(event)}>
                <sl-select name="model_type" label="Model" required>
                  ${this.models.map((model) => html`<sl-menu-item value="${model}">${model}</sl-menu-item>`)}
                </sl-select>
                <sl-input name="activation_energy_eV" data-param label="Activation Energy (eV)"></sl-input>
                <sl-input name="temp_stress_K" data-param label="Stress Temp (K)"></sl-input>
                <sl-input name="temp_use_K" data-param label="Use Temp (K)"></sl-input>
                <sl-input name="stress_stress" data-param label="Stress Level"></sl-input>
                <sl-input name="stress_use" data-param label="Use Level"></sl-input>
                <sl-input name="exponent" data-param label="Exponent"></sl-input>
                <sl-input name="strain_stress" data-param label="Strain Stress"></sl-input>
                <sl-input name="strain_use" data-param label="Strain Use"></sl-input>
                <sl-textarea name="formula" data-param label="Custom Formula"></sl-textarea>
                <div style="grid-column:1/-1; display:flex; justify-content:flex-end; gap:0.5rem;">
                  <sl-button type="reset" variant="text">Reset</sl-button>
                  <sl-button type="submit" variant="primary">Compute</sl-button>
                </div>
              </form>
              ${this.result
                ? html`<sl-alert variant="primary" open>
                    <strong>Acceleration Factor:</strong> ${Number(this.result.acceleration_factor).toFixed(3)}
                  </sl-alert>`
                : null}
            `}
      </sl-card>
    `;
  }
}

customElements.define('tdms-acceleration-panel', TdmsAccelerationPanel);




