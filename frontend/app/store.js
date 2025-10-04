class Store extends EventTarget {
  constructor() {
    super();
    this.state = {
      groups: [],
      selectedGroup: null,
      programs: [],
      selectedProgram: null,
      subsystems: [],
      components: [],
      notifications: []
    };
  }

  update(partial) {
    this.state = { ...this.state, ...partial };
    this.dispatchEvent(new CustomEvent('change', { detail: this.state }));
  }

  pushNotification(message, variant = 'info') {
    const id = crypto.randomUUID();
    const note = { id, message, variant };
    this.update({ notifications: [...this.state.notifications, note] });
    setTimeout(() => this.dismissNotification(id), 4000);
  }

  dismissNotification(id) {
    this.update({ notifications: this.state.notifications.filter((n) => n.id !== id) });
  }
}

export const store = new Store();

