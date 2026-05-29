function buildTab3UI(app, roots, intervals, method, f, tol, maxIter)
    delete(app.Tab3LeftPanel.Children);
    delete(app.Tab3RightPanel.Children);

    % Store in app for Solve re-run
    app.Tab3Roots     = roots;
    app.Tab3Intervals = intervals;
    app.Tab3Method    = method;
    app.Tab3F         = f;
    app.Tab3InputFields = {};

    nRoots = numel(roots);
    colors = {'#FF4444','#44FF88','#4488FF','#FFAA00','#FF44FF'};

    leftW  = app.Tab3LeftPanel.Position(3);
    totalH = app.Tab3LeftPanel.Position(4);
    rightW = app.Tab3RightPanel.Position(3);
    rightH = app.Tab3RightPanel.Position(4);

    % ── LEFT PANEL ──────────────────────────────────────────────────
    uilabel(app.Tab3LeftPanel, ...
        'Text', sprintf('ROOTS DETECTED: %d  (incremental scan)', nRoots), ...
        'FontWeight', 'bold', ...
        'FontColor', '#FFFFFF', ...
        'Position', [10, totalH-30, leftW-20, 22]);

    uilabel(app.Tab3LeftPanel, ...
        'Text', sprintf('Method: %s', method), ...
        'FontColor', '#AAAAAA', ...
        'Position', [10, totalH-55, leftW-20, 20]);

    panelH  = 140;
    spacing = 10;

    for k = 1:nRoots
        color = colors{mod(k-1, numel(colors)) + 1};
        yPos  = totalH - 75 - (k-1)*(panelH + spacing) - panelH;

        p = uipanel(app.Tab3LeftPanel, ...
            'Position', [10, yPos, leftW-20, panelH], ...
            'BackgroundColor', '#1E1E1E', ...
            'BorderColor', color);

        uilabel(p, ...
            'Text', sprintf('Root %d  ≈  %.4f', k, roots(k)), ...
            'FontWeight', 'bold', ...
            'FontColor', color, ...
            'FontSize', 13, ...
            'Position', [10, panelH-28, 180, 22]);

        uilabel(p, ...
            'Text', 'detected', ...
            'FontColor', '#44FF88', ...
            'BackgroundColor', '#1A3A1A', ...
            'Position', [200, panelH-28, 65, 20]);

        % Suggested interval as guide text only
        if strcmp(method, 'Newton-Raphson')
            suggestText = sprintf('Suggested x0: %.4f', roots(k));
        else
            suggestText = sprintf('Suggested interval: %.4f  to  %.4f', ...
                intervals(k,1), intervals(k,2));
        end

        uilabel(p, ...
            'Text', suggestText, ...
            'FontColor', '#AAAAAA', ...
            'Position', [10, panelH-52, leftW-40, 20]);

        % Input fields — pre-filled but editable
        if strcmp(method, 'Newton-Raphson')
            uilabel(p, 'Text', 'x0:', 'FontColor', '#FFFFFF', ...
                'Position', [10, panelH-78, 25, 20]);
          ef = uieditfield(p, 'numeric', ...
                'Value', intervals(k,1), ...
                'Position', [40, panelH-80, 100, 22]);
            app.Tab3InputFields{k} = {ef};

        else
            uilabel(p, 'Text', 'xl:', 'FontColor', '#FFFFFF', ...
                'Position', [10, panelH-78, 25, 20]);
            ef1 = uieditfield(p, 'numeric', ...
                'Value', intervals(k,1), ...
                'Position', [35, panelH-80, 85, 22]);

            uilabel(p, 'Text', 'xu:', 'FontColor', '#FFFFFF', ...
                'Position', [135, panelH-78, 25, 20]);
            ef2 = uieditfield(p, 'numeric', ...
                'Value', intervals(k,2), ...
                'Position', [160, panelH-80, 85, 22]);

            app.Tab3InputFields{k} = {ef1, ef2};
        end
    end

    % ── RIGHT PANEL ─────────────────────────────────────────────────
    tableH       = 200;
    graphH       = 280;
    tableSpacing = 40;
    currentY     = 10;

    % Graph
    ax = uiaxes(app.Tab3RightPanel, ...
        'Position', [10, currentY, rightW-20, graphH], ...
        'Color', '#1A1A1A', ...
        'XColor', '#FFFFFF', ...
        'YColor', '#FFFFFF');
    ax.Title.String = sprintf('%s  |  %d roots found', method, nRoots);
    ax.Title.Color  = '#FFFFFF';
    ax.XLabel.String = 'x';
    ax.XLabel.Color  = '#FFFFFF';
    ax.YLabel.String = 'f(x)';
    ax.YLabel.Color  = '#FFFFFF';

    xMin  = min(roots) - 2;
    xMax  = max(roots) + 2;
    xPlot = linspace(xMin, xMax, 500);
    yPlot = arrayfun(f, xPlot);
    hold(ax, 'on');
    plot(ax, xPlot, yPlot, 'b-', 'LineWidth', 2);
    yline(ax, 0, '--', 'Color', '#888888');
    for k = 1:nRoots
        color = colors{mod(k-1, numel(colors)) + 1};
        plot(ax, roots(k), 0, 'o', ...
            'MarkerFaceColor', color, ...
            'MarkerEdgeColor', color, ...
            'MarkerSize', 10);
        text(ax, roots(k), max(yPlot)*0.1, ...
            sprintf('R%d=%.4f', k, roots(k)), ...
            'Color', color, 'FontSize', 8, ...
            'HorizontalAlignment', 'center');
    end
    hold(ax, 'off');

    currentY = currentY + graphH + 10;

    uilabel(app.Tab3RightPanel, ...
        'Text', 'Graph — all roots', ...
        'FontColor', '#AAAAAA', ...
        'Position', [10, currentY, 200, 20]);

    currentY = currentY + 25;

    % Iteration tables
    colNames = getColNames(method);
    for k = 1:nRoots
        color    = colors{mod(k-1, numel(colors)) + 1};
        iterData = getIterData(f, method, intervals, roots, k, tol, maxIter);

        uitable(app.Tab3RightPanel, ...
            'Position', [10, currentY, rightW-20, tableH], ...
            'ColumnName', colNames, ...
            'Data', iterData, ...
            'FontSize', 10, ...
            'RowName', {});

        currentY = currentY + tableH + 5;

        uilabel(app.Tab3RightPanel, ...
            'Text', sprintf('Root %d — Iteration Table     x = %.4f', k, roots(k)), ...
            'FontWeight', 'bold', ...
            'FontColor', color, ...
            'Position', [10, currentY, rightW-20, 22]);

        currentY = currentY + tableSpacing;
    end
end

function data = getIterData(f, method, intervals, roots, k, tol, maxIter)
    data = {};
    try
        switch method
            case 'Bisection'
                [~, data] = bisectionMethod(f, intervals(k,1), intervals(k,2), tol, maxIter);
            case 'False Position'
                [~, data] = falsePositionMethod(f, intervals(k,1), intervals(k,2), tol, maxIter);
            case 'Newton-Raphson'
                [~, data] = newtonRaphsonMethod(f, intervals(k,1), tol, maxIter);
            case 'Secant'
                [~, data] = secantMethod(f, intervals(k,1), intervals(k,2), tol, maxIter);
        end
    catch
    end
end

function cols = getColNames(method)
    switch method
        case 'Bisection'
            cols = {'Iter','xl','xr','xu','f(xl)','f(xr)','|Ea|%','f(xl)*f(xr)','Remarks'};
        case 'False Position'
            cols = {'Iter','xl','xu','xr','f(xl)','f(xu)','f(xr)','Ea(%)','f(xl)*f(xr)','Remarks'};
        case 'Newton-Raphson'
            cols = {'Iter','xi','f(xi)','f''(xi)','xi+1','Ea(%)','Remarks'};
        case 'Secant'
            cols = {'Iter','x(i-1)','xi','x(i+1)','f(x(i-1))','f(xi)','f(x(i+1))','Ea(%)','Remarks'};
        otherwise
            cols = {};
    end
end