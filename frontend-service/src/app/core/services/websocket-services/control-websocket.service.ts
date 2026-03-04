import { Injectable } from '@angular/core';

import { WebsocketService } from './websocket.service';
import { LocoInfo } from '../../../data/models/loco.model';
import { WebSocketMessage } from '../../../data/models/loco.model';

@Injectable({
  providedIn: 'root',
})
export class ControlWebsocketService extends WebsocketService<LocoInfo> {
  protected readonly url = "ws://127.0.0.1:8000/ws/control";
  protected packageType = "LAN_X_LOCO_INFO";

  constructor() {
    super();
    this.connect();
  }

  sendCommand(message: WebSocketMessage) {
    if (this.getSocket()?.readyState === WebSocket.OPEN) {
      this.getSocket()?.send(JSON.stringify(message));
      console.log("Sende Paket: " + JSON.stringify(message));
    } else {
      console.error("Control Socket nicht verbunden!");
    }
  }
}
