import { Component, signal } from '@angular/core';
import {ControlPanel} from './pages/dashboard/components/control-panel/control-panel';

@Component({
  selector: 'app-root',
  imports: [ControlPanel],
  templateUrl: './app.html',
  styleUrl: './app.css'
})
export class App {
  protected readonly title = signal('frontend-service');
}
