ls = out.logsout;
e  = ls.getElement('az_true_deg').Values;
t  = e.Time;
e  = abs(mod(double(squeeze(e.Data)) + 180, 360) - 180);   % error de apuntado, con el salto de ±180º

t_ini = 1;                          % descarta el primer segundo (el giro inicial)
ee = e(t >= t_ini);

pct = @(x,p) local_pct(x,p);
fprintf('Error de apuntado (t >= %g s): mediana %.2f º | P95 %.2f º | máx %.2f º\n', ...
        t_ini, median(ee), pct(ee,95), max(ee));

k = find(e > 2, 1, 'last');         % último instante con error > 2º en el giro inicial
k0 = find(e <= 2, 1, 'first');
fprintf('Tiempo hasta apuntar (error <= 2º): %.1f s\n', t(k0));

function y = local_pct(x,p)
    x = sort(x(~isnan(x)));  y = x(max(1, ceil(p/100*numel(x))));
end