% estadisticas.m — estadísticas de error de la simulación
% Señales registradas necesarias: err_az_deg, err_el_deg, err_tot_deg, valido, el_valida

ls = out.logsout;
g  = @(n) double(squeeze(ls.getElement(n).Values.Data));

e_az = g('err_az_deg');
e_el = g('err_el_deg');
etot = g('err_tot_deg');
v    = g('valido')    ~= 0;     % estimación nueva en ese paso
ev   = g('el_valida') ~= 0;     % elevación observable (rango 3)

e_az = abs(mod(e_az + 180, 360) - 180);   % corrige el salto de ±180º (si ya lo estaba, no cambia nada)
e_el = abs(e_el);

fprintf('Estimación válida:        %5.1f %% del tiempo\n', 100*mean(v));
fprintf('Elevación válida:         %5.1f %% del tiempo\n', 100*mean(ev));
fprintf('Error azimut   mediana %5.2f º | P95 %5.2f º | máx %5.2f º\n', median(e_az(v)),  p95(e_az(v)),  max(e_az(v)));
fprintf('Error elevac.  mediana %5.2f º | P95 %5.2f º | máx %5.2f º\n', median(e_el(ev)), p95(e_el(ev)), max(e_el(ev)));
fprintf('Error total    mediana %5.2f º | P95 %5.2f º | máx %5.2f º\n', median(etot(ev)), p95(etot(ev)), max(etot(ev)));

% --- Distribución del error por percentiles ---
P = [10 25 50 75 90 95 99];
fprintf('\n%-10s', 'Error (º)');
fprintf('%7s', strcat('P', string(P))); fprintf('%7s\n', 'Máx');
imprime_fila('Azimut',    e_az(v),  P);
imprime_fila('Elevación', e_el(ev), P);
imprime_fila('Total',     etot(ev), P);

function y = p95(x)                  % percentil 95 sin la Statistics Toolbox
    x = sort(x(~isnan(x)));
    y = x(max(1, ceil(0.95*numel(x))));
end

function y = pct(x, p)                 % percentil p sin la Statistics Toolbox
    x = sort(x(~isnan(x)));
    y = x(max(1, ceil(p/100*numel(x))));
end

function imprime_fila(nombre, x, P)
    fprintf('%-10s', nombre);
    for p = P
        fprintf('%7.2f', pct(x, p));
    end
    fprintf('%7.2f\n', max(x));
end