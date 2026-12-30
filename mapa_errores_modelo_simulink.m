ls = out.logsout;
g  = @(n) double(squeeze(ls.getElement(n).Values.Data));

az_r = mod(g('az_true_deg'), 360);  el_r = g('el_true_deg');
e_az = abs(mod(g('err_az_deg') + 180, 360) - 180);
etot = g('err_tot_deg');
v    = g('valido') ~= 0;   ev = g('el_valida') ~= 0;

d  = 1;                                   % tamaño de celda [º]
na = 360/d;  ne = 180/d;
ia = min(floor(az_r/d) + 1, na);
ie = min(floor((el_r + 90)/d) + 1, ne);
az_c = d/2 : d : 360 - d/2;   el_c = -90 + d/2 : d : 90 - d/2;

rms_az  = mapa_rms(ia(v),  ie(v),  e_az(v),  ne, na);
rms_tot = mapa_rms(ia(ev), ie(ev), etot(ev), ne, na);

sel = ev & el_r < -80;
fprintf('Elevación real mínima registrada: %.2f º\n', min(el_r));
fprintf('Pasos con el_valida = 1 y elevación < -80º: %d de %d\n', sum(sel), sum(el_r < -80));
fprintf('Pasos con valido = 1 y elevación < -80º:    %d\n', sum(v & el_r < -80));
if any(sel)
    k = find(sel, 5);
    disp(table(el_r(k), az_r(k), etot(k), 'VariableNames', {'el_real','az_real','err_total'}))
end

dibuja(az_c, el_c, rms_az,  'Error de azimut RMS (º)',      'mapa_err_azimut_simulink.pdf');
dibuja(az_c, el_c, rms_tot, 'Error angular total RMS (º)',  'mapa_err_total_simulink.pdf');

function M = mapa_rms(ia, ie, e, ne, na)      % RMS por celda; NaN si no hay muestras
    S = accumarray([ie ia], e.^2, [ne na], @sum, NaN);
    N = accumarray([ie ia], 1,    [ne na], @sum, NaN);
    M = sqrt(S ./ N);
end

function dibuja(az_c, el_c, M, etiqueta, archivo)
    fig = figure('Color', 'w', 'Position', [100 100 900 450]);
    imagesc(az_c, el_c, M, 'AlphaData', ~isnan(M));
    set(gca, 'YDir', 'normal', 'Color', [0.85 0.85 0.85]);   % gris = sin estimación válida
    x = sort(M(~isnan(M)));  clim([0 x(ceil(0.99*numel(x)))]);
    colormap(parula);  cb = colorbar;  cb.Label.String = etiqueta;
    xlabel('Azimut (º, desde +X hacia +Y)');  ylabel('Elevación (º)');
    xticks(0:45:360);  yticks(-90:30:90);
    yline(0, '--k');
    fontname(fig, 'Times New Roman');  fontsize(fig, 14, 'points');
    exportgraphics(fig, archivo, 'ContentType', 'vector');
end