/* lib/WebSocketService.tsx */

import { io, Socket } from 'socket.io-client';

export class WebSocketService {
  private socket: Socket | null = null;
  private listeners: { [event: string]: ((data: any) => void)[] } = {};
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;
  private reconnectInterval = 2000;
  private isConnecting = false;
  private isReconnecting = false;

  constructor(private url: string = 'http://localhost:5001') {
    this.connect();
  }

  private connect() {
    if (this.isConnecting || this.socket?.connected) return;

    this.isConnecting = true;

    try {
      if (this.socket) {
        this.socket.disconnect();
        this.socket = null;
      }

      this.socket = io(this.url, {
        transports: ['websocket'],
        reconnection: true,
        reconnectionAttempts: this.maxReconnectAttempts,
        reconnectionDelay: this.reconnectInterval,
        timeout: 20000,
        autoConnect: true,
        forceNew: true,
      });

      this.socket.on('connect', () => {
        this.isConnecting = false;
        this.isReconnecting = false;
        this.reconnectAttempts = 0;
        this.emit('connected', { status: 'connected' });
      });

      this.socket.on('disconnect', (reason) => {
        this.isConnecting = false;
        this.emit('disconnected', { status: 'disconnected', reason });

        if (reason === 'io client disconnect' || reason === 'io server disconnect') return;

        if (!this.isReconnecting) {
          this.isReconnecting = true;
          setTimeout(() => {
            this.isReconnecting = false;
            this.connect();
          }, this.reconnectInterval);
        }
      });

      this.socket.on('connect_error', (error) => {
        console.error('Connection error:', error);
        this.isConnecting = false;
        this.reconnectAttempts++;

        if (this.reconnectAttempts >= this.maxReconnectAttempts) {
          this.emit('error', { error: 'Failed to connect to server' });
        } else if (!this.isReconnecting) {
          this.isReconnecting = true;
          setTimeout(() => {
            this.isReconnecting = false;
            this.connect();
          }, this.reconnectInterval);
        }
      });

      this.socket.on('token', (data) => this.emit('token', data));
      this.socket.on('query_processing', (data) => this.emit('query_processing', data));
      this.socket.on('query_result', (data) => this.emit('query_result', data));
      this.socket.on('query_error', (data) => this.emit('query_error', data));

      this.socket.on('oracle_event', (data) => this.emit('oracle_event', data));
      this.socket.on('oracle_result', (data) => this.emit('oracle_result', data));
      this.socket.on('oracle_error', (data) => this.emit('oracle_error', data));

      this.socket.on('error', (data) => {
        console.error('Server error:', data);
        this.emit('error', data);
      });
    } catch (error) {
      console.error('Error initializing socket:', error);
      this.isConnecting = false;
    }
  }

  public on(event: string, callback: (data: any) => void) {
    if (!this.listeners[event]) this.listeners[event] = [];
    this.listeners[event].push(callback);
    return () => {
      this.listeners[event] = this.listeners[event].filter((cb) => cb !== callback);
    };
  }

  public emit(event: string, data: any) {
    this.listeners[event]?.forEach((callback) => callback(data));
  }

  public send(event: string, data: any) {
    if (!this.socket) {
      this.connect();
      return false;
    }
    if (!this.socket.connected) {
      this.connect();
      return false;
    }
    this.socket.emit(event, data);
    return true;
  }

  public isConnected(): boolean {
    return !!this.socket?.connected;
  }

  public disconnect() {
    if (this.socket) {
      this.socket.disconnect();
      this.socket = null;
      this.isConnecting = false;
      this.isReconnecting = false;
    }
  }
}

export const socketService = new WebSocketService();
