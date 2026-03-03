import { Injectable } from '@angular/core';
import {Observable, Subject} from 'rxjs';

import {TelemetryData} from '../../../data/models/loco.model';


@Injectable({
  providedIn: 'root',
})
export class WebsocketService {
  private readonly TELEMETRY_URL = "ws://127.0.0.1:8000/ws/telemetry";

  private telemetrySocket: WebSocket | null = null;

  private _telemetrySubject$ = new Subject<TelemetryData>();
  public readonly locoTelemetry$: Observable<TelemetryData> = this._telemetrySubject$.asObservable()


  constructor() {
    this.connectTelemetrySocket();
  }

  private connectTelemetrySocket() {
    console.log("Verbnde Telemetrie-Socket...");
    this.telemetrySocket = new WebSocket(this.TELEMETRY_URL);

    this.telemetrySocket.onmessage = (event: MessageEvent) => {
      try {
        const data = JSON.parse(event.data);
        this._telemetrySubject$.next(data);
      } catch (e) {
        console.error("Parsing Fehler von Telemetry-Paket.", e);
      }
    };

    this.telemetrySocket.onclose = () => {
      setTimeout(() => this.connectTelemetrySocket(), 5000);
    };
  }
}
