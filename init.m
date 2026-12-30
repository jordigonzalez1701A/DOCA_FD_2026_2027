% Estimación del vector C_k (modificar si se obtienen medidas de los
% fotodiodos).
C_k_est = ones(6, 1);

% Pines fotodiodos (modificar según pinout del nano).
pin_F1 = 0;   % A0
pin_F2 = 1;   % A1
pin_F3 = 2;   % A2
pin_F4 = 3;   % A3
pin_F5 = 6;   % A4
pin_F6 = 7;   % A5
% Pin servo (digital) (modificar según pinout del nano).
pin_servo = 9;    
lcd_addr_I2C = 0x27;   % dirección I2C de la pantalla 



% Parámetro de control del filtro EMA (de 0 a 1). Mayor valor: más peso de
% la medida actual.

alpha_ema = 1.0;

% periodo de muestreo [s].
Ts_s = 0.1;   

% Señal oscura (default 0 añadir valores de fotodiodos si se caracteriza).
b_est_V = zeros(6,1);

% FOV de los fotodiodos (desde la normal del fotodiodo)
psi_deg = 75;

% Desviación típica del ruido de las lecturas de los fotodiodos (en V)
Vmax_V       = 0.38;                   % lectura a incidencia normal, valor de Ensayo 2 [V]
sigma_est_V = 0.01*Vmax_V;

% Poner a 1 para realizar tests sin el Arduino (señal artificial) o a 0
% para realizar tests con el Arduino (no olvidar flashear)!!
tests_sin_HW = 1;
%% Datos para tests sin HW (señal fotodiodo artificial)

Ck_real      = 1 + 0.008*randn(6,1);   % ganancia individual [-] (dispersión de ganancias medida 0.8%)
b_real_V     = 0.033*ones(6,1);        % offset de oscuridad [V]
b_est_V = b_real_V;
sigma_real_V = 0.01*Vmax_V;           % ruido de medida [V]
sigma_est_V = 0.01*Vmax_V;
Vref_ADC_V   = 3.3;                   % tensión de referencia del ADC [V]
n_bits_ADC   = 12;                    % resolución del ADC [bits]
n_cos_real   = 0.795;                  % Exponente ley coseno determinado experimentalmente.
n_cos_est    = 0.795;

% Calibración de la señal oscura 
n_cal = 20*(1 - tests_sin_HW);       % 2 s en la placa (Ts_s = 0.1); 0 en simulación
sigma_min_V    = Vref_ADC_V/2^n_bits_ADC;    % mínimo de σ: 1 cuenta del ADC

%% Configuración posición fotodiodos (pentágono con lado en +X)
% cfg: cara, posicion (mm), giro (deg), elevacion (deg)
cfg = { '+X', [ 50  25  0],  90, 36;    % az +36
        '+X', [ 50 -25  0], 270, 36;    % az -36
        '+Y', [  0  50  0],  90, 18;    % az +108
        '-Y', [  0 -50  0], 270, 18;    % az -108
        '-X', [-50   0  0],   0,  0;    % az 180
        '+Z', [  0   0 50],   0,  0 };  % cénit

n_fotodiodos = size(cfg, 1);
N_body = zeros(n_fotodiodos, 3);
pos_body = zeros(n_fotodiodos, 3);


% matrices de cambio de base de ejes cara a ejes cuerpo
cb_cara_global = containers.Map( ...
    {'+X', '+Y', '+Z', '-X', '-Y', '-Z'}, ...
    {[ 0  0  1;  1  0  0;  0  1  0], ...
     [-1  0  0;  0  0  1;  0  1  0], ...
     [ 1  0  0;  0  1  0;  0  0  1], ...
     [ 0  0 -1; -1  0  0;  0  1  0], ...
     [ 1  0  0;  0  0 -1;  0  1  0], ...
     [ 0  1  0;  1  0  0;  0  0 -1]});

% Cálculo de la normal de cada fotodiodo en ejes cuerpos
for i = 1:n_fotodiodos
    cara = cfg{i, 1};
    R = cb_cara_global(cara);
    giro = cfg{i, 3};
    elevacion = cfg{i, 4};
    N_cara = [sind(giro)*sind(elevacion); cosd(giro)*sind(elevacion); cosd(elevacion)];
    N_body(i, :) = (R*N_cara)';
end

N_body_real = N_body;
N_body_est = N_body;

%% Datos servo

K_servo = 0.9;
bm_deg = 2.0;
paso_max_deg = 300.0*Ts_s;
servo_rango_deg = 180.0;
servo_vel_degps = 500;

servo_centro_deg = 90;    % orden del servo con el satélite en θ = 0 (a medir)
servo_signo      = 1;     % +1 o -1 según el sentido de giro (a medir)
rango_seguro_deg = 140;   % ±70º alrededor del centro, hasta medir el recorrido real