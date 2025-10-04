import { LitElement, html, css } from '../../vendor/lit/index.js';
import { api } from '../../api.js';
import '../shared/spinner.js';
import { store } from '../../store.js';

class TdmsReliabilityDashboard extends LitElement {
  static properties = {
    fitting: { type: Boolean },
    simulationRunning: { type: Boolean },
    result: { type: Object },
    simulation: { type: Object }
  };

  static styles = css`
    :host {
      display: block;
    }
    .panels {
      display: grid;
      gap: 1.5rem;
      grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
    }
    textarea {
      min-height: 140px;
    }
  `;

  constructor() {
    super();
    this.fitting = false;
    this.simulationRunning = false;
  }

  sampleObservations() {
    return [
      { time: 120, observation_type: 'failure' },
      { time: 140, observation_type: 'failure' },
      { time: 210, observation_type: 'failure' },
      { time: 320, observation_type: 'failure' },
      { time: 350, observation_type: 'censored' }
    ];
  }

  async handleFit(event) {
    event.preventDefault();
    const form = event.target;
    let observations = [];
    try {
      observations = JSON.parse(form.observations.value || '[]');
    } catch (error) {
      store.pushNotification('Observations must be valid JSON', 'error');
      return;
    }
    this.fitting = true;
    try {
      this.result = await api.post('/reliability/fit', {
        scope_type: form.scope_type.value,
        scope_id: form.scope_id.value,
        model_type: form.model_type.value,
        observations
      });
      store.pushNotification('Reliability model fitted', 'success');
    } catch (error) {
      store.pushNotification(`Fit failed: ${error.message}`, 'error');
    } finally {
      this.fitting = false;
    }
  }

  async simulate(event) {
    event.preventDefault();
    if (!this.result?.model) {
      store.pushNotification('Fit a model first', 'error');
      return;
    }
    this.simulationRunning = true;
    try {
      this.simulation = await api.post('/reliability/simulate', {
        model_id: this.result.model.id,
        trials: Number(event.target.trials.value) || 5000
      });
      store.pushNotification('Simulation complete', 'success');
    } catch (error) {
      store.pushNotification(`Simulation failed: ${error.message}`, 'error');
    } finally {
      this.simulationRunning = false;
    }
  }

  renderFitPanel() {
    return html`
      <sl-card>
        <div slot="header"><h3>Fit Reliability Model</h3></div>
        <form class="split two" @submit=${(event) => this.handleFit(event)}>
          <sl-select label="Scope Type" name="scope_type" value="component">
            <sl-menu-item value="component">Component</sl-menu-item>
            <sl-menu-item value="subsystem">Subsystem</sl-menu-item>
            <sl-menu-item value="program">Program</sl-menu-item>
          </sl-select>
          <sl-input label="Scope ID" name="scope_id" value="demo"></sl-input>
          <sl-select label="Model" name="model_type" value="weibull">
            <sl-menu-item value="weibull">Weibull</sl-menu-item>
            <sl-menu-item value="lognormal">Lognormal</sl-menu-item>
            <sl-menu-item value="exponential">Exponential</sl-menu-item>
            <sl-menu-item value="nhpp">NHPP</sl-menu-item>
          </sl-select>
          <sl-textarea
            label="Observations (JSON)"
            name="observations"
            help-text='Provide an array of {"time": number, "observation_type": "failure" | "censored"}'
          >${JSON.stringify(this.sampleObservations(), null, 2)}</sl-textarea>
          <div style="grid-column:1/-1; display:flex; justify-content:flex-end; gap:0.5rem;">
            <sl-button variant="text" type="button" @click=${() => (this.result = null)}>Clear</sl-button>
            <sl-button variant="primary" type="submit" ?disabled=${this.fitting}>
              ${this.fitting ? html`<tdms-spinner></tdms-spinner>` : 'Fit'}
            </sl-button>
          </div>
        </form>
      </sl-card>
    `;
  }

  renderResultPanel() {
    if (!this.result?.result) {
      return html`<sl-card><p>Run a fit to view reliability metrics.</p></sl-card>`;
    }
    const r = this.result.result;
    return html`
      <sl-card>
        <div slot="header"><h3>Model Summary</h3></div>
        <div class="split two">
          <sl-card>
            <strong>B10</strong>
            <p>${r.b10?.toFixed?.(2) ?? '—'}</p>
          </sl-card>
          <sl-card>
            <strong>B50</strong>
            <p>${r.b50?.toFixed?.(2) ?? '—'}</p>
          </sl-card>
          <sl-card>
            <strong>MTTF</strong>
            <p>${r.mttf?.toFixed?.(2) ?? '—'}</p>
          </sl-card>
          <sl-card>
            <strong>Failure Rate</strong>
            <p>${r.failure_rate ? r.failure_rate.toFixed(6) : '—'}</p>
          </sl-card>
        </div>
      </sl-card>
    `;
  }

  renderSimulationPanel() {
    return html`
      <sl-card>
        <div slot="header"><h3>Monte Carlo Simulation</h3></div>
        <form class="split two" @submit=${(event) => this.simulate(event)}>
          <sl-input name="trials" label="Trials" value="5000"></sl-input>
          <div style="grid-column:1/-1; display:flex; justify-content:flex-end; gap:0.5rem;">
            <sl-button variant="primary" type="submit" ?disabled=${this.simulationRunning}>
              ${this.simulationRunning ? html`<tdms-spinner></tdms-spinner>` : 'Run Simulation'}
            </sl-button>
          </div>
        </form>
        ${this.simulation?.simulation
          ? html`
              <p><strong>Trials:</strong> ${this.simulation.simulation.trials}</p>
              <p><strong>Reliability Curve Samples:</strong> ${this.simulation.simulation.results.reliability_curve.time.length}</p>
            `
          : html`<p>Run a simulation to view results.</p>`}
      </sl-card>
    `;
  }

  render() {
    return html`
      <div class="panels">
        ${this.renderFitPanel()} ${this.renderResultPanel()} ${this.renderSimulationPanel()}
      </div>
    `;
  }
}

customElements.define('tdms-reliability-dashboard', TdmsReliabilityDashboard);




