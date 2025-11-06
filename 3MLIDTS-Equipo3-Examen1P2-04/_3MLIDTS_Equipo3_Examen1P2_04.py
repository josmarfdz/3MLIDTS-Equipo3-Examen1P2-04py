import tkinter as tk
from tkinter import messagebox
from winsound import MessageBeep
from datetime import date
import serial
import time
import threading
import string
import re
import mysql.connector

arduino_port = "COM5"
baud_rate = 9600
arduino = None

def conectar():
    global arduino
    try:
        arduino = serial.Serial(arduino_port, baud_rate)
        time.sleep(2)
        lbCon.config(text="Estado: conectado", fg="green")
        messagebox.showinfo("Conexion", "Conexion establecida")
        start_reading()
    except serial.SerialException:
        messagebox.showinfo("Error", "No se pudo establecer conexion")

def desconectar():
    global arduino
    if arduino and arduino.is_open:
        arduino.close()
        lbCon.config(text="Estado: Desconectado", fg="red")
        messagebox.showinfo("Conexion", "Conexion terminada")
    else:
        messagebox.showwarning("Advertencia", "No hay conexion activa")

def enviar_limite():
    global arduino
    if arduino and arduino.is_open:
        try:
            limite = tbLimTemp.get()
            if limite.isdigit():
                arduino.write(f"{limite}".encode())
                messagebox.showinfo("Enviado", f"Limite de temperatura ({limite} C) enviado")
            else:
                messagebox.showerror("Error", "Ingrese un valor numerico para el limite")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo enviar el limite: {e}")
    else: 
        messagebox.showwarning("Advertencia", "Conectese al arduino antes de enviar el limite")

def read_from_arduino():
    global arduino
    while arduino and arduino.is_open:
        try:
            data = arduino.readline().decode().strip()
            if "Temperatura" in data:
                temp_value = data.split(":")[1].strip.split(" ")[0]
                lbTemp.config(text = f"{temp_value} C")
            time.sleep(1)
        except Exception as e:
            print(f"Error Leyendo datos: {e}")
            break

def start_reading():
    thread = threading.Thread(target=read_from_arduino)
    thread.daemon = True
    thread.start()

ventana = tk.Tk()
ventana.title("Correccion examen practico 4")
ventana.geometry("300x550")

lbTitleTemp = tk.Label(ventana, text = "Temperatura actual", font=("Arial", 12))
lbTitleTemp.pack(pady=10)

lbTemp = tk.Label(ventana, text="-- C", font=("Arial", 24))
lbTemp.pack()

lbCon = tk.Label(ventana, text= "Estado: Desconectado", fg = "Red", font=("Arial", 10))
lbCon.pack(pady=5)

lbLimitTemp = tk.Label(ventana, text="Limite de temperatura:")
lbLimitTemp.pack(pady = 5)
tbLimTemp = tk.Entry(ventana, width=10)
tbLimTemp.pack(pady = 5)

btnEnviar = tk.Button(ventana, text="Enviar Limite", command=enviar_limite, font=("Arial", 10))
btnEnviar.pack(pady=5)

btnConectar = tk.Button(ventana, text="Conectar", command=conectar, font=("Arial", 10))
btnConectar.pack(pady=5)

btnDesconectar = tk.Button(ventana, text="Desconectar", command=desconectar, font=("Arial", 10))
btnDesconectar.pack(pady=5)

def insertar(nombres, apellidos,fecha):
    try:
        conexion = mysql.connector.Connect(
            host="localhost",
            user="root",
            password="1234++",
            database="exapractico4",
            port=3306
            )

        cursor = conexion.cursor()
        stringQuery = "INSERT INTO usuarios(nombre, apellido, fecha) VALUES(%s,%s,%s)"
        valores = nombres, apellidos, fecha
        cursor.execute(stringQuery, valores)
        conexion.commit()
        conexion.close()
        messagebox.showinfo("Insercion correcta a la base de datos", "Los datos fueron guardados")
    except mysql.connector.Error as err:
        messagebox.showerror("ERROR DE CONEXION A LA BASE DE DATOS", f"El error encontrado es: {err}")

def guardar_datos():
    nombres = entry_nombres.get()
    apellidos = entry_apellidos.get()
    fecha = date.today()

    if (es_texto_valido(nombres) and es_texto_valido(apellidos)):

        datos = f"Nombres: {nombres}\nApellidos: {apellidos}\nFecha: {fecha}"

        messagebox.showinfo("Informacion", "Datos guardados con exito:\n\n" + datos)

        limpiar_campos()
    else:
        messagebox.showerror("Error", "Por favor, ingrese datos validos en los campos.")

    insertar(nombres, apellidos, fecha)

def limpiar_campos():
    entry_nombres.delete(0, tk.END)
    entry_apellidos.delete(0, tk.END)

def es_texto_valido(valor):
    return bool(re.match("^[a-zA-Z\s]+$", valor))

label_nombres = tk.Label(ventana, text="Nombres:")
label_nombres.pack()
entry_nombres = tk.Entry(ventana)
entry_nombres.pack()

label_apellidos = tk.Label(ventana, text="Apellidos:")
label_apellidos.pack()
entry_apellidos = tk.Entry(ventana)
entry_apellidos.pack()

btn_guardar = tk.Button(ventana, text="Guardar", command=guardar_datos)
btn_guardar.pack()

btn_borrar = tk.Button(ventana, text="Borrar Campos", command=limpiar_campos)
btn_borrar.pack()

ventana.mainloop()