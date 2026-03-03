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
