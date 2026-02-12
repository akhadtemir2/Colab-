from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import sqlite3
from urllib.parse import parse_qs, urlparse

class AGZUHandler(BaseHTTPRequestHandler):
    
    def do_GET(self):
       
        
       
        if self.path == '/' or self.path == '/index.html':
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            
            with open('templates/index.html', 'rb') as f:
                self.wfile.write(f.read())
       
        elif self.path == '/static/style.css':
            self.send_response(200)
            self.send_header('Content-type', 'text/css; charset=utf-8')
            self.end_headers()
            
            with open('static/style.css', 'rb') as f:
                self.wfile.write(f.read())
        
       
        elif self.path == '/api/models':
            self.send_response(200)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.end_headers()
            
            try:
                conn = sqlite3.connect('database.db')
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                cursor.execute("SELECT * FROM models")
                models = [dict(row) for row in cursor.fetchall()]
                
                conn.close()
                
                self.wfile.write(json.dumps(models, ensure_ascii=False).encode('utf-8'))
            except Exception as e:
                error = {'error': str(e)}
                self.wfile.write(json.dumps(error, ensure_ascii=False).encode('utf-8'))
        
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'404 Not Found')
    
    def do_POST(self):
        
        
        if self.path == '/api/search':
            
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            params = json.loads(post_data.decode('utf-8'))
            
       
            flow_liq = params.get('flow_liquid', 0)
            flow_gas = params.get('flow_gas', 0)
            pressure = params.get('pressure', 0)
            temp = params.get('temperature', 0)
            water = params.get('water_content', 0)
            visc = params.get('viscosity', 0)
            
            try:
                
                conn = sqlite3.connect('database.db')
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
               
                query = '''
                    SELECT * FROM models WHERE
                        (flow_liquid_min IS NULL OR flow_liquid_min <= ?) AND
                        (flow_liquid_max IS NULL OR flow_liquid_max >= ?) AND
                        (flow_gas_min IS NULL OR flow_gas_min <= ?) AND
                        (flow_gas_max IS NULL OR flow_gas_max >= ?) AND
                        (pressure_min IS NULL OR pressure_min <= ?) AND
                        (pressure_max IS NULL OR pressure_max >= ?) AND
                        (temp_min IS NULL OR temp_min <= ?) AND
                        (temp_max IS NULL OR temp_max >= ?) AND
                        (water_content_min IS NULL OR water_content_min <= ?) AND
                        (water_content_max IS NULL OR water_content_max >= ?) AND
                        (viscosity_max IS NULL OR viscosity_max >= ?)
                '''
                
                cursor.execute(query, (
                    flow_liq, flow_liq, 
                    flow_gas, flow_gas,
                    pressure, pressure,
                    temp, temp,
                    water, water,
                    visc
                ))
                
                results = [dict(row) for row in cursor.fetchall()]
                conn.close()
               
                self.send_response(200)
                self.send_header('Content-type', 'application/json; charset=utf-8')
                self.end_headers()
                self.wfile.write(json.dumps(results, ensure_ascii=False).encode('utf-8'))
                
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-type', 'application/json; charset=utf-8')
                self.end_headers()
                error = {'error': f'Ошибка базы данных: {str(e)}'}
                self.wfile.write(json.dumps(error, ensure_ascii=False).encode('utf-8'))
        
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'404 Not Found')
    
    def log_message(self, format, *args):
       
        print(f"[ЗАПРОС] {self.address_string()} - {format % args}")


def run_server(port=8000):
    
    server_address = ('', port)
    httpd = HTTPServer(server_address, AGZUHandler)
    print(f"""

                          
  http://localhost:{port}                 


    """)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print(".")


if __name__ == '__main__':
    run_server()
