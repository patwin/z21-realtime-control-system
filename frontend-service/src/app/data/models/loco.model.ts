export interface LocoInfo {
  Type: string;
  LocoAddress: number;
  Direction: "forward" | "backward";
  Step: number;
  Mode: number;
  Busy: boolean;
  Light: boolean;
  Functions: {[key: string]: boolean};
  Timestamp_Recorded?: number;
}


export interface TelemetryData {
  Type: string;
  LocoAddress: number;
  ReceiveCounter: number;
  ErrorCounter: number;
  Options: number;
  Speed: number;
  QoS: number;
  Timestamp_Recorded: number;
}

export interface LocoFunctionPayload {
  LocoAddress: number;
  FunctionIndex?: number;
  SwitchType: "on" | "off" | "toggle";
}

export interface LocoCommandPayload {
  LocoAddress: number;
  Step: number;
  Direction: "forward" | "backward";
  EmergencyStop: boolean;
}

export interface WebSocketMessage {
  Type: "LAN_X_SET_LOCO_FUNCTION" | "LAN_X_SET_LOCO_DRIVE";
  Payload: LocoCommandPayload | LocoFunctionPayload;
}
