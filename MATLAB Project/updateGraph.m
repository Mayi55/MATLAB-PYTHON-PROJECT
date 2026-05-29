function updateGraph(app, result)
% UPDATEGRAPH
% FIX: Function curve appeared as straight line for nonlinear functions.
% ROOT CAUSE: Too few sample points (500) and poor axis scaling.
% FIX APPLIED:
%   1. Increased to 2000 sample points — smooth curves guaranteed.
%   2. Smart axis scaling — zooms around roots with padding.
%   3. Improved line thickness, markers, labels, legend, grid.
%   4. Dynamic y-axis clipping — prevents spikes from compressing graph.

    resetGraph(app);

    try
        f = createFunctionHandle(app.EquationField.Value);
    catch
        return;
    end

    method = app.MethodDropDown.Value;
    x1     = app.Input1Field.Value;
    x2     = app.Input2Field.Value;

    % ---- Build x range ----
    switch method
        case 'Incremental Search'
            xStart = x1;
            xEnd   = x1 + x2 * app.MaxIterField.Value;
            if xEnd <= xStart || (xEnd - xStart) > 100
                xEnd = xStart + max(x2 * 20, 5);
            end

        case 'Newton-Raphson'
            if ~isempty(result.roots) && any(isfinite(result.roots))
                validRoots = result.roots(isfinite(result.roots));
                center = mean(validRoots);
            else
                center = x1;
            end
            span   = max(range(validRoots) * 1.5, 4) + 2;
            xStart = center - span/2;
            xEnd   = center + span/2;

        otherwise
            span   = abs(x2 - x1);
            margin = max(span * 0.25, 0.5);
            xStart = x1 - margin;
            xEnd   = x2 + margin;
    end

    if xStart >= xEnd
        xStart = xStart - 2;
        xEnd   = xEnd   + 2;
    end

    % ---- FIX: Use 2000 points for smooth nonlinear curves ----
    xRange = linspace(xStart, xEnd, 2000);
    y      = nan(size(xRange));

    for i = 1:length(xRange)
        try
            val = f(xRange(i));
            if isfinite(val)
                y(i) = val;
            end
        catch
            y(i) = NaN;
        end
    end

    % ---- FIX: Smart y-axis clipping ----
    finiteY = y(isfinite(y));
    if isempty(finiteY)
        return;
    end

    yMedian = median(abs(finiteY));
    yClip   = max(yMedian * 8, 5);
    y(abs(y) > yClip) = NaN;

    % ---- Plot function curve ----
    plot(app.UIAxes, xRange, y, ...
        'Color',     [0.20 0.55 1.00], ...
        'LineWidth',  2.5, ...
        'DisplayName', sprintf('f(x) = %s', app.EquationField.Value));
    hold(app.UIAxes, 'on');

    % ---- Zero line ----
    yline(app.UIAxes, 0, ...
        'Color',     [0.65 0.65 0.65], ...
        'LineWidth',  1.2, ...
        'LineStyle', '--', ...
        'DisplayName', 'y = 0');

    % ---- Input bound markers ----
    boundColor = [1.00 0.75 0.00];
    try
        plot(app.UIAxes, x1, f(x1), 's', ...
            'MarkerSize',      10, ...
            'MarkerFaceColor', boundColor, ...
            'MarkerEdgeColor', [0.60 0.45 0.00], ...
            'LineWidth',       1.5, ...
            'DisplayName',     sprintf('xl/xi = %.3f', x1));
        text(app.UIAxes, x1, f(x1), ...
            sprintf('  xl=%.3f', x1), ...
            'FontSize',   10, ...
            'FontWeight', 'bold', ...
            'Color',      [0.80 0.60 0.00]);
    catch, end

    if ~strcmp(method, 'Newton-Raphson')
        try
            plot(app.UIAxes, x2, f(x2), 's', ...
                'MarkerSize',      10, ...
                'MarkerFaceColor', [1.00 0.50 0.10], ...
                'MarkerEdgeColor', [0.60 0.30 0.05], ...
                'LineWidth',       1.5, ...
                'DisplayName',     sprintf('xu = %.3f', x2));
            text(app.UIAxes, x2, f(x2), ...
                sprintf('  xu=%.3f', x2), ...
                'FontSize',   10, ...
                'FontWeight', 'bold', ...
                'Color',      [0.70 0.35 0.05]);
        catch, end
    end

    % ---- Root markers ----
    colors = [
        0.95 0.20 0.20;
        0.10 0.80 0.30;
        0.95 0.55 0.10;
        0.60 0.10 0.90;
        0.10 0.65 0.90;
        0.90 0.10 0.60
    ];

    numRoots = numel(result.roots);
    legendEntries = {};

    for k = 1:numRoots
        r = result.roots(k);
        if ~isfinite(r), continue; end

        c = colors(mod(k-1, size(colors,1)) + 1, :);

        try, yr = f(r); catch, yr = 0; end

        % Vertical drop line to x-axis
        plot(app.UIAxes, [r r], [0 yr], ...
            'Color',     [c, 0.5], ...   % semi-transparent
            'LineStyle', ':', ...
            'LineWidth',  1.5, ...
            'HandleVisibility', 'off');

        % Root marker — large filled circle
        plot(app.UIAxes, r, yr, 'o', ...
            'MarkerSize',      14, ...
            'MarkerFaceColor', c, ...
            'MarkerEdgeColor', c * 0.6, ...
            'LineWidth',        2.0, ...
            'DisplayName',     sprintf('Root %d = %.5f', k, r));

        % Root label
        yOffset = (max(finiteY) - min(finiteY)) * 0.06;
        text(app.UIAxes, r, yr + yOffset, ...
            sprintf('  R%d\n  %.5f', k, r), ...
            'FontSize',          11, ...
            'FontWeight',       'bold', ...
            'Color',             c * 0.75, ...
            'HorizontalAlignment', 'left', ...
            'VerticalAlignment', 'bottom');

        legendEntries{end+1} = sprintf('Root %d = %.5f', k, r); %#ok<AGROW>
    end

    hold(app.UIAxes, 'off');

    % ---- Axis formatting ----
    grid(app.UIAxes, 'on');
    app.UIAxes.GridAlpha       = 0.25;
    app.UIAxes.MinorGridAlpha  = 0.15;
    app.UIAxes.FontSize        = 11;
    app.UIAxes.FontWeight      = 'normal';
    app.UIAxes.LineWidth       = 1.2;
    app.UIAxes.Box             = 'on';
    app.UIAxes.XColor          = [0.85 0.85 0.85];
    app.UIAxes.YColor          = [0.85 0.85 0.85];

    xlabel(app.UIAxes, 'x',    'FontSize', 13, 'FontWeight', 'bold');
    ylabel(app.UIAxes, 'f(x)', 'FontSize', 13, 'FontWeight', 'bold');

    % ---- FIX: Smart axis limits — zoom around roots ----
    if numRoots > 0
        validRoots = result.roots(isfinite(result.roots));
        if ~isempty(validRoots)
            rMin   = min(validRoots);
            rMax   = max(validRoots);
            rSpan  = max(rMax - rMin, 1);
            xPad   = rSpan * 0.4;
            xLimL  = max(xStart, rMin - xPad);
            xLimR  = min(xEnd,   rMax + xPad);
            if xLimR > xLimL
                app.UIAxes.XLim = [xLimL, xLimR];
            end

            % Y limits based on clipped data in visible x range
            inRange = xRange >= xLimL & xRange <= xLimR;
            yVis    = y(inRange);
            yVis    = yVis(isfinite(yVis));
            if ~isempty(yVis)
                yPad = (max(yVis) - min(yVis)) * 0.20;
                yPad = max(yPad, 0.5);
                app.UIAxes.YLim = [min(yVis) - yPad, max(yVis) + yPad];
            end
        end
    end

    % ---- Title ----
    if numRoots == 1
        titleStr = sprintf('%s  |  Root: x = %.6f', method, result.roots(1));
    elseif numRoots > 1
        titleStr = sprintf('%s  |  %d roots found', method, numRoots);
    else
        titleStr = method;
    end

    title(app.UIAxes, titleStr, ...
        'FontSize',   13, ...
        'FontWeight', 'bold', ...
        'Interpreter', 'none');

    % ---- Legend ----
    legend(app.UIAxes, ...
        'Location',  'best', ...
        'FontSize',   9, ...
        'Box',        'off', ...
        'TextColor',  app.UIAxes.XColor);
end


function resetGraph(app)
% RESETGRAPH  Clears axes cleanly.
    cla(app.UIAxes);
    title(app.UIAxes,  'Numerical Method Graph', ...
        'FontSize', 13, 'FontWeight', 'bold');
    xlabel(app.UIAxes, 'x',    'FontSize', 13, 'FontWeight', 'bold');
    ylabel(app.UIAxes, 'f(x)', 'FontSize', 13, 'FontWeight', 'bold');
    grid(app.UIAxes, 'on');
    app.UIAxes.FontSize = 11;
end