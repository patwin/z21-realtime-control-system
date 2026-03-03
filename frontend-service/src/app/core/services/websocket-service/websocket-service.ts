import { Injectable } from '@angular/core';
import {Observable, Subject} from 'rxjs';

import {LocoInfo, TelemetryData} from '../../../data/models/loco.model';


@Injectable({
  providedIn: 'root',
})
export class WebsocketService {
  private readonly TELEMETRY_URL = "ws://127.0.0.1:8000/ws/telemetry";
  private readonly CONTROL_URL = "ws://127.0.0.1:8000/ws/control";

  private telemetrySocket: WebSocket | null = null;
  private controlSocket: WebSocket | null = null;

  private _telemetrySubject$ = new Subject<TelemetryData>();
  public readonly locoTelemetry$: Observable<TelemetryData> = this._telemetrySubject$.asObservable()

  private _controlSubject$ = new Subject<LocoInfo>();
  public readonly locoInfo$ =  this._controlSubject$.asObservable();


  constructor() {
    this.connectTelemetrySocket();
    this.connectControlSocket()
  }

  private connectTelemetrySocket() {
    console.log("Verbnde Telemetrie-Socket...");
    this.telemetrySocket = new WebSocket(this.TELEMETRY_URL);

    this.telemetrySocket.onmessage = (event: MessageEvent) => {
      try {
        const data = JSON.parse(event.data);
        this._telemetrySubject$.next(data);
      } catch (e) {
        console.error("Parsing Fehler von LAN_RAILCOM_DATACHANGED-Paket.", e);
      }
    };

    this.telemetrySocket.onclose = () => {
      setTimeout(() => this.connectTelemetrySocket(), 5000);
    };
  }

  private connectControlSocket() {
    console.log("Verbinde Control-Socket...");
    this.controlSocket = new WebSocket(this.CONTROL_URL);

    this.controlSocket.onmessage = (event: MessageEvent) => {
      try {
        const data = JSON.parse(event.data);
        this._controlSubject$.next(data);
      } catch (e) {
        console.error("Parsing Fehler von LAN_X_LOCO_INFO-Paket: ", e);
      }
    };

    this.controlSocket.onclose = () => {
      setTimeout(() => this.connectControlSocket(), 3000);
    }
  }
}
