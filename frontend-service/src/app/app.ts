import { Component, signal } from '@angular/core';

import {ControlPanelComponent} from './pages/dashboard/components/control-panel/control-panel.component';

@Component({
  selector: 'app-root',
  imports: [ControlPanelComponent],
  templateUrl: './app.html',
  styleUrl: './app.css'
})
export class App {
  protected readonly title = signal('frontend-service');
}
