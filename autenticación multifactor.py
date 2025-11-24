#-----------------------Librerias
#   No creo que ocupen instalar esto porque ya lo han usado pero por si acaso:
#   Instalar OpenCV (cv2)
#   pip install opencv-python
#   
#   Instalar Matplotlib (pyplot)
#   pip install matplotlib
#   
#   Instalar MTCNN para detección facial:
#   pip install mtcnn
#
#   Instalar TensorFlow (necesario para MTCNN)
#   pip install tensorflow
#
#   Instalar NumPy:
#   pip install numpy
#   
#   Instalar Pillow (PIL para imágenes):
#   pip install pillow
#   
#   Con esto se instala todo al mismo tiempo  :
#   pip install opencv-python matplotlib mtcnn numpy pillow tenserflow
#
#--------------------------------------------

from tkinter import *
import hashlib
import binascii
import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2' #No Borrar
import cv2
from matplotlib import pyplot
from mtcnn.mtcnn import MTCNN
import numpy as np
from PIL import Image, ImageTk
import threading
from datetime import datetime

# Variables globales para manejo de cámara
cap = None
camera_running = False
current_frame = None
captured_facial_image = None 

# Variables para rastrear ventanas abiertas
global_pantalla1 = None
global_pantalla2 = None
global_facial_reg_window = None
global_facial_login_window = None
global_welcome_screen = None
global_facial_admin_window = None
global_users_window = None

# Variables globales para etiquetas de mensajes
global_pantalla1_msg = None
global_pantalla2_msg = None
global_facial_reg_window_msg = None
global_facial_login_window_msg = None
global_facial_admin_window_msg = None

# Variables para almacenar datos temporales de usuario
temp_username = None
temp_password = None
temp_login_username = None

btn_registro_facial = None
btn_login_facial = None

# Paleta de colores
PRIMARY_COLOR = "#4b86b4"
SECONDARY_COLOR = "#63b3ed"
ACCENT_COLOR = "#2a9d8f"
WARNING_COLOR = "#e76f51"
BG_COLOR = "#f8f9fa"
TEXT_COLOR = "#2d3748"
BUTTON_COLOR = "#3498db"
BUTTON_HOVER = "#2980b9"
ADMIN_COLOR = "#9b59b6"

# Estilo de fuentes
TITLE_FONT = ("Verdana", 18, "bold")
LABEL_FONT = ("Arial", 11)
BUTTON_FONT = ("Arial", 10, "bold")

#---------------- Funciones para gestionar mensajes --------------------
def clear_message(msg_label):
    if msg_label and msg_label.winfo_exists():
        msg_label.config(text="")

def show_message(msg_label, text, color="red"):
    if msg_label and msg_label.winfo_exists():
        msg_label.config(text=text, fg=color)
        msg_label.pack(pady=5)

#------------------------- Funciones para manejo de cámara --------------------------------------------
def start_camera(label_widget):
    global cap, camera_running
    cap = cv2.VideoCapture(0)
    camera_running = True
    show_camera(label_widget)

def stop_camera():
    global cap, camera_running
    camera_running = False
    if cap is not None:
        cap.release()

def show_camera(label_widget):
    global camera_running
    if camera_running:
        ret, frame = cap.read()
        if ret:
            # Aplicar flip horizontal para efecto espejo
            frame = cv2.flip(frame, 1)
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            global current_frame
            current_frame = frame.copy()
            img = Image.fromarray(frame)
            imgtk = ImageTk.PhotoImage(image=img)
            label_widget.imgtk = imgtk
            label_widget.configure(image=imgtk)
        label_widget.after(10, lambda: show_camera(label_widget))

def capture_image():
    global current_frame
    if current_frame is not None:
        return current_frame.copy()  # Devuelve una copia, no la referencia
    return None

#------------------------ Funcion que se encargara de registrar el usuario ---------------------
def registrar_usuario():
    clear_message(global_pantalla1_msg)
    
    usuario_info = usuario.get().strip()
    contra_info = contra.get()
    
    # Validaciones existentes...
    if not usuario_info:
        show_message(global_pantalla1_msg, "❌ El nombre de usuario no puede estar vacío")
        return
    elif os.path.exists(usuario_info):
        show_message(global_pantalla1_msg, "❌ Usuario ya existe")
        return
    
    # Validar contraseña
    error_msg = ""
    if len(contra_info) < 8 or len(contra_info) > 16:
        error_msg = "❌ La contraseña debe tener entre 8 y 16 caracteres"
    elif not any(char.isupper() for char in contra_info):
        error_msg = "❌ La contraseña debe contener al menos 1 letra mayúscula"
    elif not any(char.isdigit() for char in contra_info):
        error_msg = "❌ La contraseña debe contener al menos 1 número"
    
    if error_msg:
        show_message(global_pantalla1_msg, error_msg)
        return

    # Ahora procedemos directamente al registro facial
    # Guardamos temporalmente los datos en variables globales
    global temp_username, temp_password
    temp_username = usuario_info
    temp_password = contra_info
    
    # Abrimos la ventana de registro facial
    registro_facial()

#--------------------------- Funcion para almacenar el registro facial --------------------------------------
def save_facial_image():
    clear_message(global_facial_reg_window_msg)
    global captured_facial_image, temp_username, temp_password

    # Usar la imagen capturada, NO capturar una nueva
    if captured_facial_image is None:
        show_message(global_facial_reg_window_msg, "❌ No se ha capturado ninguna imagen")
        return

    if not temp_username or not temp_password:
        show_message(global_facial_reg_window_msg, "❌ Error en los datos de usuario")
        return

    # Pasar la imagen capturada (no current_frame ni capture_image())
    show_image_confirmation(captured_facial_image, temp_username, temp_password)

def show_image_confirmation(frame, username, password):
    """Muestra una ventana de confirmación con la imagen capturada"""
    confirmation_window = Toplevel(global_facial_reg_window)
    confirmation_window.title("Confirmar Registro")
    confirmation_window.geometry("600x600")
    confirmation_window.configure(bg=BG_COLOR)
    confirmation_window.resizable(False, False)
    
    Label(confirmation_window, text="Confirmar Registro Completo", 
          font=TITLE_FONT, bg=BG_COLOR).pack(pady=10)
    
    # Convertir el frame a RGB si no lo está ya
    if frame is not None:
        if len(frame.shape) == 3 and frame.shape[2] == 3:  # Si ya es RGB
            img = Image.fromarray(frame)
        else:  # Si es BGR (como viene de OpenCV)
            img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        
        img.thumbnail((550, 400))
        imgtk = ImageTk.PhotoImage(image=img)
        
        img_label = Label(confirmation_window, image=imgtk, bg="black")
        img_label.image = imgtk
        img_label.pack(pady=10)
        
    Label(confirmation_window, text=f"Usuario: {username}", 
          font=LABEL_FONT, bg=BG_COLOR).pack()
    
    Label(confirmation_window, text="¿Desea completar el registro con estos datos?", 
          font=LABEL_FONT, bg=BG_COLOR).pack(pady=5)
    
    btn_frame = Frame(confirmation_window, bg=BG_COLOR)
    btn_frame.pack(pady=10)
    
    Button(btn_frame, text="Confirmar", font=BUTTON_FONT, 
           bg=ACCENT_COLOR, fg="white", activebackground="#258e81",
           command=lambda: complete_registration(frame, username, password, confirmation_window)).pack(side=LEFT, padx=10)
    
    Button(btn_frame, text="Cancelar", font=BUTTON_FONT, 
           bg=WARNING_COLOR, fg="white", activebackground="#d35400",
           command=confirmation_window.destroy).pack(side=LEFT, padx=10)
    
def complete_registration(frame, username, password, window):
    """Guarda ambos factores de autenticación"""
    try:
        # 1. Guardar la imagen facial
        cv2.imwrite(username+".jpg", cv2.cvtColor(frame, cv2.COLOR_RGB2BGR))
        if not process_facial_image(username+".jpg"):
            raise Exception("No se detectó rostro válido")
        
        # 2. Guardar los datos del usuario con la contraseña hasheada
        hashed_password = hash_password(password)
        
        with open(username, "w") as f:
            f.write(username + "\n")
            f.write(hashed_password + "\n")
            f.write(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        
        show_message(global_pantalla1_msg, "✅ Registro Exitoso (Contraseña + Facial)", "green")
        window.destroy()
        stop_camera()
        close_facial_reg_window()
        
    except Exception as e:
        show_message(global_facial_reg_window_msg, f"❌ Error en el registro: {str(e)}")
        if os.path.exists(username+".jpg"):
            os.remove(username+".jpg")

def process_and_save_image(frame, username, window):
    """Procesa y guarda la imagen confirmada"""
    # Convertir y guardar la imagen
    cv2.imwrite(username+".jpg", cv2.cvtColor(frame, cv2.COLOR_RGB2BGR))
    if process_facial_image(username+".jpg"):
        # Crear archivo con fecha de creación para el usuario facial
        with open(username, "w") as f:
            f.write(username + "\n")
            f.write("facial_auth\n")  # Contraseña especial para usuarios faciales
            f.write(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        
        show_message(global_pantalla1_msg, "✅ Registro Facial Exitoso", "green")
        window.destroy()
        stop_camera()
        close_facial_reg_window()
    else:
        show_message(global_facial_reg_window_msg, "❌ No se detectó rostro válido. Intente nuevamente")

def process_facial_image(img_path):
    """Procesa la imagen facial y devuelve True si se detectó un rostro"""
    def reg_rostro(img, lista_resultados):
        data = pyplot.imread(img)
        for i in range(len(lista_resultados)):
            x1,y1,ancho, alto = lista_resultados[i]['box']
            x2,y2 = x1 + ancho, y1 + alto
            cara_reg = data[y1:y2, x1:x2]
            cara_reg = cv2.resize(cara_reg,(150,200), interpolation = cv2.INTER_CUBIC)
            cv2.imwrite(img_path, cara_reg)
            return True
        return False
    
    pixeles = pyplot.imread(img_path)
    detector = MTCNN()
    caras = detector.detect_faces(pixeles)
    if caras:
        return reg_rostro(img_path, caras)
    else:
        os.remove(img_path)
        return False

#--------------------------- Funciones para registro facial --------------------------------------
def registro_facial():
    # Validar que el nombre de usuario no esté vacío
    if not usuario.get().strip():
        show_message(global_pantalla1_msg, "❌ Debe ingresar un nombre de usuario")
        return
    
    global global_facial_reg_window, camera_label, global_facial_reg_window_msg
    
    # Si la ventana ya existe, traerla al frente
    if global_facial_reg_window and global_facial_reg_window.winfo_exists():
        global_facial_reg_window.lift()
        return
    
    global_facial_reg_window = Toplevel(global_pantalla1)
    global_facial_reg_window.title("Registro Facial")
    global_facial_reg_window.geometry("800x600")
    global_facial_reg_window.configure(bg=BG_COLOR)
    global_facial_reg_window.resizable(False, False)
    
    # Frame para la cámara
    camera_frame = Frame(global_facial_reg_window, bg=BG_COLOR)
    camera_frame.pack(pady=10)
    
    Label(camera_frame, text="Coloque su rostro frente a la cámara", 
          font=LABEL_FONT, bg=BG_COLOR).pack(pady=5)
    
    camera_label = Label(camera_frame, bg="black", width=600, height=400)
    camera_label.pack()
    
    # Etiqueta para mensajes
    global_facial_reg_window_msg = Label(global_facial_reg_window, text="", font=LABEL_FONT, bg=BG_COLOR)
    global_facial_reg_window_msg.pack(pady=5)
    
    # Iniciar cámara en un hilo para no bloquear la interfaz
    threading.Thread(target=start_camera, args=(camera_label,), daemon=True).start()
    
    # Frame para botones
    btn_frame = Frame(global_facial_reg_window, bg=BG_COLOR)
    btn_frame.pack(pady=10)
    
    # Botones de control
    btn_capture = Button(btn_frame, text="Capturar", font=BUTTON_FONT, 
                         bg=BUTTON_COLOR, fg="white", activebackground=BUTTON_HOVER,
                         command=lambda: show_capture_options(btn_frame))
    btn_capture.pack(side=LEFT, padx=5)
    
    global_facial_reg_window.protocol("WM_DELETE_WINDOW", close_facial_reg_window)

#--------------------------- Funciones para cerrar ventanas de registro facial ----------------------
def close_facial_reg_window():
    global global_facial_reg_window, global_facial_reg_window_msg
    stop_camera()
    if global_facial_reg_window:
        global_facial_reg_window.destroy()
    global_facial_reg_window = None
    global_facial_reg_window_msg = None

#--------------------------- Funciones para manejar opciones de captura facial ----------------------
def show_capture_options(btn_frame):
    global captured_facial_image
    try:
        # Verificar si el frame todavía existe
        if not btn_frame.winfo_exists():
            return
        
        # Guardar el frame actual al presionar "Capturar"
        captured_facial_image = capture_image()
            
        # Limpiar completamente el frame de botones
        for widget in btn_frame.winfo_children():
            widget.destroy()
        
        # Crear nuevos botones
        btn_save = Button(btn_frame, text="Visualizar", font=BUTTON_FONT, 
                         bg=ACCENT_COLOR, fg="white", activebackground="#258e81",
                         command=save_facial_image)
        btn_save.pack(side=LEFT, padx=5)
        
        btn_retry = Button(btn_frame, text="Reintentar", font=BUTTON_FONT, 
                          bg=BUTTON_COLOR, fg="white", activebackground=BUTTON_HOVER,
                          command=lambda: restart_camera(btn_frame))
        btn_retry.pack(side=LEFT, padx=5)
        
        btn_cancel = Button(btn_frame, text="Cancelar", font=BUTTON_FONT, 
                           bg=WARNING_COLOR, fg="white", activebackground="#d35400",
                           command=close_facial_reg_window)
        btn_cancel.pack(side=LEFT, padx=5)
    except:
        # Si hay algún error con el frame, simplemente retornar
        return

#--------------------------- Función para reiniciar el frame de captura -----------------------------
def restart_camera(btn_frame):
    try:
        # Verificar si el frame todavía existe
        if not btn_frame.winfo_exists():
            return
            
        # Limpiar completamente el frame de botones
        for widget in btn_frame.winfo_children():
            widget.destroy()
        
        # Restaurar solo el botón de captura
        btn_capture = Button(btn_frame, text="Capturar", font=BUTTON_FONT, 
                            bg=BUTTON_COLOR, fg="white", activebackground=BUTTON_HOVER,
                            command=lambda: show_capture_options(btn_frame))
        btn_capture.pack(side=LEFT, padx=5)
    except:
        return
    
#--------------------------- Funciones para manejo de contraseñas --------------------------------------    
def hash_password(password):
    """Hash a password for storing."""
    salt = hashlib.sha256(os.urandom(60)).hexdigest().encode('ascii')
    pwdhash = hashlib.pbkdf2_hmac('sha512', password.encode('utf-8'), 
                                salt, 100000)
    pwdhash = binascii.hexlify(pwdhash)
    return (salt + pwdhash).decode('ascii')

def verify_password(stored_password, provided_password):
    """Verify a stored password against one provided by user"""
    salt = stored_password[:64]
    stored_password = stored_password[64:]
    pwdhash = hashlib.pbkdf2_hmac('sha512', 
                                provided_password.encode('utf-8'), 
                                salt.encode('ascii'), 
                                100000)
    pwdhash = binascii.hexlify(pwdhash).decode('ascii')
    return pwdhash == stored_password

#--------------------------- Funcion para validar datos de registro --------------------------------------
def validar_datos_registro():
    clear_message(global_pantalla1_msg)
    
    usuario_info = usuario.get().strip()
    contra_info = contra.get()
    
    # Validaciones (las mismas que antes)
    if not usuario_info:
        show_message(global_pantalla1_msg, "❌ El nombre de usuario no puede estar vacío")
        return
    elif os.path.exists(usuario_info):
        show_message(global_pantalla1_msg, "❌ Usuario ya existe")
        return
    
    error_msg = ""
    if len(contra_info) < 8 or len(contra_info) > 16:
        error_msg = "❌ La contraseña debe tener entre 8 y 16 caracteres"
    elif not any(char.isupper() for char in contra_info):
        error_msg = "❌ La contraseña debe contener al menos 1 letra mayúscula"
    elif not any(char.isdigit() for char in contra_info):
        error_msg = "❌ La contraseña debe contener al menos 1 número"
    
    if error_msg:
        show_message(global_pantalla1_msg, error_msg)
        return
    
    # Si todo está bien, habilitar el botón de registro facial
    btn_registro_facial.config(state=NORMAL)
    show_message(global_pantalla1_msg, "✓ Datos válidos. Ahora complete el registro facial", "green")
    
    # Guardar temporalmente los datos
    global temp_username, temp_password
    temp_username = usuario_info
    temp_password = contra_info

#--------------------------- Funcion para verificar login facial --------------------------------------
def validar_login_facial():
    clear_message(global_facial_login_window_msg)
    
    global current_frame, temp_login_username, global_pantalla2
    
    if not temp_login_username:
        show_message(global_facial_login_window_msg, "❌ Error en los datos de sesión")
        return
    
    if current_frame is None:
        show_message(global_facial_login_window_msg, "❌ No se ha capturado ninguna imagen")
        return
    
    # Guardar imagen temporal para comparación
    temp_img_path = temp_login_username+"_temp_login.jpg"
    cv2.imwrite(temp_img_path, cv2.cvtColor(current_frame, cv2.COLOR_RGB2BGR))
    
    # Procesar imagen
    if not process_login_image(temp_img_path, temp_login_username):
        show_message(global_pantalla2_msg, "❌ Autenticación facial fallida")
        return
    
    # Si todo está bien, limpiar y mostrar pantalla de bienvenida
    os.remove(temp_img_path)
    stop_camera()
    close_facial_login_window()
    if global_pantalla2:
        global_pantalla2.destroy()
        global_pantalla2 = None
    show_message(global_pantalla2_msg, "✅ Inicio de Sesión Exitoso", "green")
    pantalla_bienvenida(temp_login_username)

def process_login_image(img_path, usuario_login):
    def log_rostro(img):
        data = pyplot.imread(img)
        detector = MTCNN()
        caras = detector.detect_faces(data)
        if caras:
            x1,y1,ancho,alto = caras[0]['box']
            x2,y2 = x1 + ancho, y1 + alto
            cara_reg = data[y1:y2, x1:x2]
            cara_reg = cv2.resize(cara_reg,(150,200), interpolation = cv2.INTER_CUBIC)
            cv2.imwrite(img_path, cara_reg)
            return True
        return False
    
    if log_rostro(img_path):
        # Comprobar si es admin
        if usuario_login == "admin":
            img_ref = "admin_face.jpg"
        else:
            img_ref = usuario_login+".jpg"
            
        if os.path.exists(img_ref):
            rostro_reg = cv2.imread(img_ref,0)
            rostro_log = cv2.imread(img_path,0)
            similitud = orb_sim(rostro_reg, rostro_log)
            if similitud >= 0.90:
                show_message(global_pantalla2_msg, "✅ Inicio de Sesión Exitoso", "green")
                pantalla_bienvenida(usuario_login)
            else:
                show_message(global_pantalla2_msg, "❌ Rostro incorrecto")
        else:
            show_message(global_pantalla2_msg, "❌ Usuario no encontrado")
    else:
        show_message(global_pantalla2_msg, "❌ No se detectó rostro")

def orb_sim(img1,img2):
    orb = cv2.ORB_create()
    kpa, descr_a = orb.detectAndCompute(img1, None)
    kpb, descr_b = orb.detectAndCompute(img2, None)
    comp = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck = True)
    matches = comp.match(descr_a, descr_b)
    regiones_similares = [i for i in matches if i.distance < 70]
    if len(matches) == 0:
        return 0
    return len(regiones_similares)/len(matches)

#--------------------------- Funciones para manejo de login facial --------------------------------------
def login_facial():
    global global_facial_login_window, camera_label_login, global_facial_login_window_msg, temp_login_username

    # Verifica que ya se haya validado el usuario antes
    if not temp_login_username:
        show_message(global_pantalla2_msg, "❌ Primero valide sus credenciales")
        return
    
    # Si la ventana ya existe, traerla al frente
    if global_facial_login_window and global_facial_login_window.winfo_exists():
        global_facial_login_window.lift()
        return
    
    global_facial_login_window = Toplevel(global_pantalla2)
    global_facial_login_window.title("Login Facial")
    global_facial_login_window.geometry("800x600")
    global_facial_login_window.configure(bg=BG_COLOR)
    global_facial_login_window.resizable(False, False)
    
    # Frame para la cámara
    camera_frame = Frame(global_facial_login_window, bg=BG_COLOR)
    camera_frame.pack(pady=10)
    
    Label(camera_frame, text="Mire directamente a la cámara", 
          font=LABEL_FONT, bg=BG_COLOR).pack(pady=5)
    
    Label(camera_frame, text=f"Usuario: {temp_login_username}", 
      font=LABEL_FONT, bg=BG_COLOR).pack(pady=5)
    
    camera_label_login = Label(camera_frame, bg="black", width=600, height=400)
    camera_label_login.pack()
    
    # Etiqueta para mensajes
    global_facial_login_window_msg = Label(global_facial_login_window, text="", font=LABEL_FONT, bg=BG_COLOR)
    global_facial_login_window_msg.pack(pady=5)
    
    # Iniciar cámara
    threading.Thread(target=start_camera, args=(camera_label_login,), daemon=True).start()
    
    # Botón de validación
    btn_validate = Button(global_facial_login_window, text="Validar", font=BUTTON_FONT, 
                          bg=ACCENT_COLOR, fg="white", activebackground="#258e81",
                          command=validar_login_facial)
    btn_validate.pack(pady=10)
    
    global_facial_login_window.protocol("WM_DELETE_WINDOW", close_facial_login_window)

def close_facial_login_window():
    global global_facial_login_window, global_facial_login_window_msg
    stop_camera()
    if global_facial_login_window:
        global_facial_login_window.destroy()
    global_facial_login_window = None
    global_facial_login_window_msg = None

#------------------------- Funcion para verificar login tradicional ------------------------------------
def verificacion_login():
    global global_pantalla2, temp_login_username
    clear_message(global_pantalla2_msg)
    
    log_usuario = verificacion_usuario.get().strip()
    log_contra = verificacion_contra.get()

    if not log_usuario:
        show_message(global_pantalla2_msg, "❌ Debe ingresar un nombre de usuario")
        return

    usuario_entrada2.delete(0, END)
    contra_entrada2.delete(0, END)

    if not os.path.exists(log_usuario):
        show_message(global_pantalla2_msg, "❌ Usuario no encontrado")
        return

    with open(log_usuario, "r") as f:
        user_data = f.read().splitlines()
    
    if len(user_data) < 2 or not verify_password(user_data[1], log_contra):
        show_message(global_pantalla2_msg, "❌ Contraseña Incorrecta")
        return

    # Si el usuario es admin y no tiene imagen facial, permitir acceso solo con contraseña
    if log_usuario == "admin" and not os.path.exists("admin_face.jpg"):
        global temp_login_username
        btn_login_facial.config(state=DISABLED)
        show_message(global_pantalla2_msg, "✓ Credenciales válidas. Registre su rostro en la siguiente pantalla", "green")
        temp_login_username = log_usuario

        # Cerrar ventana de login y mostrar bienvenida
        if global_pantalla2:
            global_pantalla2.destroy()
            global_pantalla2 = None
        pantalla_bienvenida(log_usuario)
        return

    # Si la contraseña es correcta, habilitar autenticación facial
    btn_login_facial.config(state=NORMAL)
    show_message(global_pantalla2_msg, "✓ Credenciales válidas. Ahora complete la autenticación facial", "green")
    
    # Guardar temporalmente el usuario
    temp_login_username = log_usuario

#------------------------- Pantalla de Bienvenida -----------------------------------------------------
def pantalla_bienvenida(usuario):
    global global_welcome_screen
    # Si la ventana ya existe, traerla al frente
    if global_welcome_screen and global_welcome_screen.winfo_exists():
        global_welcome_screen.lift()
        return
    
    global_welcome_screen = Toplevel(pantalla)
    global_welcome_screen.title("Bienvenido")
    global_welcome_screen.geometry("800x600")
    global_welcome_screen.configure(bg=BG_COLOR)
    
    # Panel lateral
    panel_lateral = Frame(global_welcome_screen, bg=PRIMARY_COLOR, width=200)
    panel_lateral.pack(side=LEFT, fill=Y)
    
    Label(panel_lateral, text="Opciones", font=("Arial", 14, "bold"), 
          bg=PRIMARY_COLOR, fg="white").pack(pady=20)
    
    # Opciones adicionales para admin
    if usuario == "admin":
        Button(panel_lateral, text="Registrar mi rostro", font=("Arial", 12), 
               bg=ADMIN_COLOR, fg="white", activebackground="#8e44ad",
               command=registrar_rostro_admin, width=15, height=2).pack(pady=10)
        
        Button(panel_lateral, text="Ver usuarios", font=("Arial", 12), 
               bg=ACCENT_COLOR, fg="white", activebackground="#258e81",
               command=ver_usuarios, width=15, height=2).pack(pady=10)
    
    Button(panel_lateral, text="Cerrar Sesión", font=("Arial", 12), 
           bg=WARNING_COLOR, fg="white", activebackground="#d35400",
           command=cerrar_sesion, width=15, height=2).pack(pady=10)
    
    # Área principal
    main_frame = Frame(global_welcome_screen, bg=BG_COLOR)
    main_frame.pack(side=RIGHT, fill=BOTH, expand=True, padx=20, pady=20)
    
    Label(main_frame, text=f"Bienvenido {usuario}", font=TITLE_FONT, 
          bg=BG_COLOR, fg=TEXT_COLOR).pack(pady=50)
    
    Label(main_frame, text="Sistema de Autenticación Segura", 
          font=("Arial", 16), bg=BG_COLOR, fg=SECONDARY_COLOR).pack(pady=10)
    
    # Imagen decorativa (opcional)
    img_frame = Frame(main_frame, bg=BG_COLOR)
    img_frame.pack(pady=20)
    
    # Espacio para una imagen (simulado con un label)
    img_label = Label(img_frame, text="👤", font=("Arial", 100), 
                     bg=BG_COLOR, fg=ACCENT_COLOR)
    img_label.pack()
    
    # Configurar cierre de ventana
    global_welcome_screen.protocol("WM_DELETE_WINDOW", cerrar_sesion)

def cerrar_sesion():
    global global_welcome_screen
    # Si el usuario es admin, verifica si tiene rostro registrado
    if temp_login_username == "admin" and not os.path.exists("admin_face.jpg"):
        show_message(None, "Debe registrar su rostro antes de cerrar sesión.", "red")
        registrar_rostro_admin()
        return
    stop_camera()
    if global_welcome_screen:
        global_welcome_screen.destroy()
    global_welcome_screen = None
    pantalla.deiconify()  # Mostrar pantalla principal nuevamente

#------------------------- Funciones para pantallas de registro y login --------------------------------
def registro():
    global global_pantalla1, usuario, contra, usuario_entrada, contra_entrada, global_pantalla1_msg
    
    global_pantalla1 = Toplevel(pantalla)
    global_pantalla1.title("Registro")
    global_pantalla1.geometry("400x400")  # Aumentamos el tamaño para mejor disposición
    global_pantalla1.configure(bg=BG_COLOR)
    global_pantalla1.resizable(False, False)
    
    usuario = StringVar()
    contra = StringVar()
    
    # Título
    Label(global_pantalla1, text="Registro de Usuario", font=TITLE_FONT, 
          bg=BG_COLOR, fg=TEXT_COLOR).pack(pady=15)
    
    # Instrucciones
    Label(global_pantalla1, text="Complete ambos pasos de registro:", 
          font=LABEL_FONT, bg=BG_COLOR).pack()
    
    # Frame para formulario
    form_frame = Frame(global_pantalla1, bg=BG_COLOR)
    form_frame.pack(pady=10)
    
    # Paso 1: Datos básicos
    Label(form_frame, text="1. Ingrese usuario y contraseña:", 
          font=LABEL_FONT, bg=BG_COLOR).grid(row=0, column=0, columnspan=2, sticky="w", pady=5)
    
    Label(form_frame, text="Usuario *", font=LABEL_FONT, bg=BG_COLOR).grid(row=1, column=0, sticky="w", pady=5)
    usuario_entrada = Entry(form_frame, font=LABEL_FONT, width=25, textvariable=usuario)
    usuario_entrada.grid(row=1, column=1, pady=5, padx=5)
    
    Label(form_frame, text="Contraseña *", font=LABEL_FONT, bg=BG_COLOR).grid(row=2, column=0, sticky="w", pady=5)
    contra_entrada = Entry(form_frame, font=LABEL_FONT, width=25, show="*", textvariable=contra)
    contra_entrada.grid(row=2, column=1, pady=5, padx=5)
    
    # Paso 2: Registro facial
    Label(form_frame, text="2. Complete el registro facial:", 
          font=LABEL_FONT, bg=BG_COLOR).grid(row=3, column=0, columnspan=2, sticky="w", pady=10)
    
    # Etiqueta para mensajes
    global_pantalla1_msg = Label(global_pantalla1, text="", font=LABEL_FONT, bg=BG_COLOR)
    global_pantalla1_msg.pack(pady=5)
    
    # Botones en un frame separado
    btn_frame = Frame(global_pantalla1, bg=BG_COLOR)
    btn_frame.pack(pady=10)
    
    # Botón de registro tradicional (ahora paso 1)
    Button(btn_frame, text="Validar Datos", font=BUTTON_FONT, 
           bg=BUTTON_COLOR, fg="white", activebackground=BUTTON_HOVER,
           width=20, height=1, command=validar_datos_registro).pack(pady=5)
    
    # Botón de registro facial (ahora paso 2)
    Button(btn_frame, text="Registro Facial", font=BUTTON_FONT, 
           bg=ACCENT_COLOR, fg="white", activebackground="#258e81",
           width=20, height=1, command=registro_facial, state=DISABLED).pack(pady=5)
    
    # Guardamos referencia al botón facial para habilitarlo después
    global btn_registro_facial
    btn_registro_facial = btn_frame.winfo_children()[1]
    
    global_pantalla1.protocol("WM_DELETE_WINDOW", close_pantalla1)

def close_pantalla1():
    global global_pantalla1, global_pantalla1_msg
    if global_pantalla1:
        global_pantalla1.destroy()
    global_pantalla1 = None
    global_pantalla1_msg = None

def login():
    global global_pantalla2, verificacion_usuario, verificacion_contra, usuario_entrada2, contra_entrada2, global_pantalla2_msg
    
    global_pantalla2 = Toplevel(pantalla)
    global_pantalla2.title("Login")
    global_pantalla2.geometry("400x400")  # Aumentamos el tamaño
    global_pantalla2.configure(bg=BG_COLOR)
    global_pantalla2.resizable(False, False)
    
    # Título
    Label(global_pantalla2, text="Inicio de Sesión", font=TITLE_FONT, 
          bg=BG_COLOR, fg=TEXT_COLOR).pack(pady=15)
    
    # Instrucciones
    Label(global_pantalla2, text="Complete ambos pasos de autenticación:", 
          font=LABEL_FONT, bg=BG_COLOR).pack()
    
    # Frame para formulario
    form_frame = Frame(global_pantalla2, bg=BG_COLOR)
    form_frame.pack(pady=10)
    
    # Paso 1: Credenciales básicas
    Label(form_frame, text="1. Ingrese usuario y contraseña:", 
          font=LABEL_FONT, bg=BG_COLOR).grid(row=0, column=0, columnspan=2, sticky="w", pady=5)
    
    verificacion_usuario = StringVar()
    verificacion_contra = StringVar()
    
    Label(form_frame, text="Usuario *", font=LABEL_FONT, bg=BG_COLOR).grid(row=1, column=0, sticky="w", pady=5)
    usuario_entrada2 = Entry(form_frame, font=LABEL_FONT, width=25, textvariable=verificacion_usuario)
    usuario_entrada2.grid(row=1, column=1, pady=5, padx=5)
    
    Label(form_frame, text="Contraseña *", font=LABEL_FONT, bg=BG_COLOR).grid(row=2, column=0, sticky="w", pady=5)
    contra_entrada2 = Entry(form_frame, font=LABEL_FONT, width=25, show="*", textvariable=verificacion_contra)
    contra_entrada2.grid(row=2, column=1, pady=5, padx=5)
    
    # Paso 2: Autenticación facial
    Label(form_frame, text="2. Complete la autenticación facial:", 
          font=LABEL_FONT, bg=BG_COLOR).grid(row=3, column=0, columnspan=2, sticky="w", pady=10)
    
    # Etiqueta para mensajes
    global_pantalla2_msg = Label(global_pantalla2, text="", font=LABEL_FONT, bg=BG_COLOR)
    global_pantalla2_msg.pack(pady=5)
    
    # Botones en un frame separado
    btn_frame = Frame(global_pantalla2, bg=BG_COLOR)
    btn_frame.pack(pady=10)
    
    # Botón de inicio tradicional (ahora paso 1)
    Button(btn_frame, text="Validar Credenciales", font=BUTTON_FONT, 
           bg=BUTTON_COLOR, fg="white", activebackground=BUTTON_HOVER,
           width=20, height=1, command=verificacion_login).pack(pady=5)
    
    # Botón de inicio facial (ahora paso 2)
    Button(btn_frame, text="Autenticación Facial", font=BUTTON_FONT, 
           bg=ACCENT_COLOR, fg="white", activebackground="#258e81",
           width=20, height=1, command=login_facial, state=DISABLED).pack(pady=5)
    
    # Guardamos referencia al botón facial para habilitarlo después
    global btn_login_facial
    btn_login_facial = btn_frame.winfo_children()[1]
    
    global_pantalla2.protocol("WM_DELETE_WINDOW", close_pantalla2)

def close_pantalla2():
    global global_pantalla2, global_pantalla2_msg
    if global_pantalla2:
        global_pantalla2.destroy()
    global_pantalla2 = None
    global_pantalla2_msg = None

#------------------------- Funciones para administrador -----------------------------------------------
def admin_exists():
    return os.path.exists("admin")

def registrar_admin():
    contra_info = contra_admin.get()
    
    # Validar que la contraseña no esté vacía
    if not contra_info:
        Label(pantalla, text="❌ La contraseña no puede estar vacía", fg="red", 
              font=LABEL_FONT, bg=BG_COLOR).pack(pady=5)
        return

    # Validar si el administrador ya existe
    if os.path.exists("admin"):
        Label(pantalla, text="❌ Administrador ya registrado", fg="red", 
              font=LABEL_FONT, bg=BG_COLOR).pack(pady=5)
        return

    # Hashear la contraseña del admin
    hashed_password = hash_password(contra_info)
    
    archivo = open("admin", "w")
    archivo.write("admin\n")
    archivo.write(hashed_password + "\n")  # Guardamos el hash
    # Guardar fecha de creación
    fecha_creacion = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    archivo.write(fecha_creacion)
    archivo.close()

    contra_entrada_admin.delete(0, END)

    Label(pantalla, text="✅ Administrador registrado exitosamente", fg="green", 
          font=LABEL_FONT, bg=BG_COLOR).pack(pady=5)
    
    # Esperar 2 segundos y mostrar pantalla principal
    pantalla.after(2000, pantalla_principal_content)

def registro_admin_content():
    # Limpiar pantalla principal
    for widget in pantalla.winfo_children():
        widget.destroy()
    
    pantalla.title("Registro de Administrador")
    pantalla.geometry("400x350")
    pantalla.configure(bg=BG_COLOR)
    pantalla.resizable(False, False)
    
    global contra_admin, contra_entrada_admin
    contra_admin = StringVar()
    
    # Título
    Label(pantalla, text="Registro de Administrador", font=TITLE_FONT, 
          bg=BG_COLOR, fg=TEXT_COLOR).pack(pady=15)
    
    Label(pantalla, text="Primera ejecución: debe registrar un administrador", 
          font=LABEL_FONT, bg=BG_COLOR).pack()
    
    # Formulario
    form_frame = Frame(pantalla, bg=BG_COLOR)
    form_frame.pack(pady=15)
    
    Label(form_frame, text="Usuario *", font=LABEL_FONT, bg=BG_COLOR).grid(row=0, column=0, sticky="w", pady=5)
    Label(form_frame, text="admin", font=LABEL_FONT, bg=BG_COLOR, fg="black").grid(row=0, column=1, pady=5, padx=5, sticky="w")
    
    Label(form_frame, text="Contraseña *", font=LABEL_FONT, bg=BG_COLOR).grid(row=1, column=0, sticky="w", pady=5)
    contra_entrada_admin = Entry(form_frame, font=LABEL_FONT, width=25, show="*", textvariable=contra_admin)
    contra_entrada_admin.grid(row=1, column=1, pady=5, padx=5)
    
    # Botón de registro
    btn_frame = Frame(pantalla, bg=BG_COLOR)
    btn_frame.pack(pady=15)
    
    Button(btn_frame, text="Registrar Administrador", font=BUTTON_FONT, 
           bg=BUTTON_COLOR, fg="white", activebackground=BUTTON_HOVER,
           width=20, height=1, command=registrar_admin).pack(pady=5)

#------------------- Funciones nuevas para el administrador ------------------------------------
def registrar_rostro_admin():
    global global_facial_admin_window, camera_label_admin, global_facial_admin_window_msg
    
    # Si la ventana ya existe, traerla al frente
    if global_facial_admin_window and global_facial_admin_window.winfo_exists():
        global_facial_admin_window.lift()
        return
    
    global_facial_admin_window = Toplevel(global_welcome_screen)
    global_facial_admin_window.title("Registro Facial de Administrador")
    global_facial_admin_window.geometry("800x600")
    global_facial_admin_window.configure(bg=BG_COLOR)
    global_facial_admin_window.resizable(False, False)
    
    # Frame para la cámara
    camera_frame = Frame(global_facial_admin_window, bg=BG_COLOR)
    camera_frame.pack(pady=10)
    
    Label(camera_frame, text="Coloque su rostro frente a la cámara", 
          font=LABEL_FONT, bg=BG_COLOR).pack(pady=5)
    
    camera_label_admin = Label(camera_frame, bg="black", width=600, height=400)
    camera_label_admin.pack()
    
    # Etiqueta para mensajes
    global_facial_admin_window_msg = Label(global_facial_admin_window, text="", font=LABEL_FONT, bg=BG_COLOR)
    global_facial_admin_window_msg.pack(pady=5)
    
    # Iniciar cámara
    threading.Thread(target=start_camera, args=(camera_label_admin,), daemon=True).start()
    
    # Frame para botones
    btn_frame = Frame(global_facial_admin_window, bg=BG_COLOR)
    btn_frame.pack(pady=10)
    
    # Botones de control
    btn_capture = Button(btn_frame, text="Capturar", font=BUTTON_FONT, 
                         bg=BUTTON_COLOR, fg="white", activebackground=BUTTON_HOVER,
                         command=lambda: show_admin_capture_options(btn_frame))
    btn_capture.pack(side=LEFT, padx=5)
    
    global_facial_admin_window.protocol("WM_DELETE_WINDOW", close_facial_admin_window)

def close_facial_admin_window():
    global global_facial_admin_window, global_facial_admin_window_msg
    stop_camera()
    if global_facial_admin_window:
        global_facial_admin_window.destroy()
    global_facial_admin_window = None
    global_facial_admin_window_msg = None

def show_admin_capture_options(btn_frame):
    # Limpiar botones anteriores
    for widget in btn_frame.winfo_children():
        widget.destroy()
    
    # Nuevos botones
    btn_save = Button(btn_frame, text="Guardar", font=BUTTON_FONT, 
                      bg=ACCENT_COLOR, fg="white", activebackground="#258e81",
                      command=save_admin_facial)
    btn_save.pack(side=LEFT, padx=5)
    
    btn_retry = Button(btn_frame, text="Reintentar", font=BUTTON_FONT, 
                       bg=BUTTON_COLOR, fg="white", activebackground=BUTTON_HOVER,
                       command=lambda: restart_admin_camera(btn_frame))
    btn_retry.pack(side=LEFT, padx=5)
    
    btn_cancel = Button(btn_frame, text="Cancelar", font=BUTTON_FONT, 
                        bg=WARNING_COLOR, fg="white", activebackground="#d35400",
                        command=close_facial_admin_window)
    btn_cancel.pack(side=LEFT, padx=5)

def restart_admin_camera(btn_frame):
    # Limpiar botones y restaurar botón de captura
    for widget in btn_frame.winfo_children():
        widget.destroy()
    
    btn_capture = Button(btn_frame, text="Capturar", font=BUTTON_FONT, 
                         bg=BUTTON_COLOR, fg="white", activebackground=BUTTON_HOVER,
                         command=lambda: show_admin_capture_options(btn_frame))
    btn_capture.pack(side=LEFT, padx=5)

def save_admin_facial():
    global current_frame
    if current_frame is not None:
        # Guardar la imagen del admin como "admin_face.jpg"
        cv2.imwrite("admin_face.jpg", cv2.cvtColor(current_frame, cv2.COLOR_RGB2BGR))
        # Procesar la imagen para extraer el rostro
        process_facial_image("admin_face.jpg")
        
        show_message(global_facial_admin_window_msg, "✅ Rostro de administrador guardado", "green")
        stop_camera()
        close_facial_admin_window()

def ver_usuarios():
    global global_users_window
    
    # Si la ventana ya existe, traerla al frente
    if global_users_window and global_users_window.winfo_exists():
        global_users_window.lift()
        return
    
    global_users_window = Toplevel(global_welcome_screen)
    global_users_window.title("Usuarios Registrados")
    global_users_window.geometry("600x400")
    global_users_window.configure(bg=BG_COLOR)
    
    # Frame para la tabla
    table_frame = Frame(global_users_window, bg=BG_COLOR)
    table_frame.pack(fill=BOTH, expand=True, padx=20, pady=20)
    
    # Cabecera
    Label(table_frame, text="Usuarios Registrados", font=TITLE_FONT, 
          bg=BG_COLOR, fg=TEXT_COLOR).pack(pady=10)
    
    # Crear tabla con Scrollbar
    scrollbar = Scrollbar(table_frame)
    scrollbar.pack(side=RIGHT, fill=Y)
    
    listbox = Listbox(table_frame, width=70, height=15, 
                     yscrollcommand=scrollbar.set,
                     font=("Arial", 11), bg="white", bd=0)
    listbox.pack(fill=BOTH, expand=True, pady=10)
    scrollbar.config(command=listbox.yview)
    
    # Obtener todos los archivos de usuarios
    archivos = os.listdir()
    usuarios = []
    
    # Filtrar solo archivos de usuarios (excluir archivos de sistema y admin)
    for archivo in archivos:
        if archivo != "admin" and archivo != "admin_face.jpg" and not archivo.endswith(".py") and not archivo.endswith(".jpg") and not archivo.endswith(".png"):
            usuarios.append(archivo)
    
    # Agregar el admin si existe
    if os.path.exists("admin"):
        usuarios.append("admin")
    
    # Mostrar usuarios en la lista
    for usuario in usuarios:
        try:
            with open(usuario, "r") as f:
                lineas = f.readlines()
                nombre = lineas[0].strip()
                # Obtener fecha de creación (tercera línea)
                fecha_creacion = "Fecha no disponible"
                if len(lineas) >= 3:
                    fecha_creacion = lineas[2].strip()
                
                listbox.insert(END, f"Usuario: {nombre} - Registrado el: {fecha_creacion}")
        except:
            listbox.insert(END, f"Usuario: {usuario} - Error al leer información")
    
    # Si no hay usuarios
    if not usuarios:
        listbox.insert(END, "No hay usuarios registrados")
    
    # Configurar cierre de ventana
    global_users_window.protocol("WM_DELETE_WINDOW", lambda: (global_users_window.destroy(), setattr(globals(), 'global_users_window', None)))

#------------------------- Pantalla Principal ---------------------------------------------------------
def pantalla_principal_content():
    # Limpiar pantalla principal
    for widget in pantalla.winfo_children():
        widget.destroy()
    
    pantalla.title("Sistema de Autenticación")
    pantalla.geometry("500x400")
    pantalla.configure(bg=BG_COLOR)
    pantalla.resizable(False, False)
    
    # Encabezado
    header = Frame(pantalla, bg=PRIMARY_COLOR, height=80)
    header.pack(fill=X)
    
    Label(header, text="Sistema de Autenticación Segura", 
          fg="white", font=TITLE_FONT, bg=PRIMARY_COLOR).pack(pady=20)
    
    # Contenido principal
    main_content = Frame(pantalla, bg=BG_COLOR)
    main_content.pack(expand=True, fill=BOTH, padx=40, pady=30)
    
    Label(main_content, text="Bienvenido al Sistema", 
          font=("Arial", 14), bg=BG_COLOR, fg=TEXT_COLOR).pack(pady=20)
    
    Label(main_content, text="Seleccione una opción:", 
          font=LABEL_FONT, bg=BG_COLOR).pack(pady=10)
    
    # Botones principales
    btn_frame = Frame(main_content, bg=BG_COLOR)
    btn_frame.pack(pady=20)
    
    btn_login = Button(btn_frame, text="Iniciar Sesión", height="2", width="20", 
                      font=BUTTON_FONT, bg=BUTTON_COLOR, fg="white", 
                      activebackground=BUTTON_HOVER, command=login)
    btn_login.pack(pady=10)
    
    btn_registro = Button(btn_frame, text="Registro", height="2", width="20", 
                        font=BUTTON_FONT, bg=ACCENT_COLOR, fg="white", 
                        activebackground="#258e81", command=registro)
    btn_registro.pack(pady=10)
    
    # Footer
    footer = Frame(pantalla, bg=PRIMARY_COLOR, height=40)
    footer.pack(fill=X, side=BOTTOM)
    Label(footer, text="Sistema de Seguridad v1.0", 
          fg="white", font=("Arial", 9), bg=PRIMARY_COLOR).pack(pady=10)

#------------------------- Función para manejar el cierre de la ventana principal ----------------------
def on_main_close():
    # Si el admin está logueado y no tiene rostro, forzar registro facial
    if temp_login_username == "admin" and not os.path.exists("admin_face.jpg"):
        show_message(None, "Debe registrar su rostro antes de salir.", "red")
        registrar_rostro_admin()
        return
    pantalla.destroy()
#------------------------- Inicialización de la aplicación --------------------------------------------
pantalla = Tk()
pantalla.geometry("500x400")
pantalla.title("Sistema de Autenticación")
pantalla.configure(bg=BG_COLOR)
pantalla.resizable(False, False)

pantalla.protocol("WM_DELETE_WINDOW", on_main_close)

# Verificar si existe administrador
if admin_exists():
    pantalla_principal_content()
else:
    registro_admin_content()

pantalla.mainloop()