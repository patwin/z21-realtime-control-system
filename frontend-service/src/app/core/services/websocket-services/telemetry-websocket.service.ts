import { Injectable } from '@angular/core';
import { merge, of, timer } from 'rxjs';
import { switchMap, startWith, shareReplay, map } from 'rxjs/operators';

import {WebsocketService} from './websocket.service';
import {TelemetryData} from '../../../data/models/loco.model';

@Injectable({
  providedIn: 'root',
})
export class TelemetryWebsocketService extends WebsocketService<TelemetryData> {
  protected readonly url = "ws://127.0.0.1:8000/ws/telemetry"
  protected packageType = "LAN_RAILCOM_DATACHANGED";

  constructor() {
    super();
    this.connect();
  }


  public isOnline$ = this.getDataSubject$().pipe(
    switchMap(() => merge(of(true), timer(2000).pipe(map(() => false)))),
    startWith(false),
    shareReplay(1),
  )
}
