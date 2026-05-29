function plotGraph(ax, f, graphData, root)

    % Clear old graph
    cla(ax);

    % Safety check
    if isempty(graphData)
        title(ax, 'No Graph Data');
        return;
    end

    % Extract x and y
    x = graphData.x;
    y = graphData.y;

    % Validate data
    if isempty(x) || isempty(y)
        title(ax, 'Invalid Graph Data');
        return;
    end

    % Plot function
    plot(ax, x, y, ...
        'b', ...
        'LineWidth', 2);

    hold(ax, 'on');

    % X and Y axis lines
    xline(ax, 0, 'k');
    yline(ax, 0, 'k');

    % Plot root point safely
    if ~isempty(root)

        try

            yRoot = f(root);

            plot(ax, root, yRoot, ...
                'ro', ...
                'MarkerSize', 10, ...
                'MarkerFaceColor', 'r');

        catch
            % Ignore plotting root if function fails
        end

    end

    % Styling
    grid(ax, 'on');

    xlabel(ax, 'x');
    ylabel(ax, 'f(x)');
    title(ax, 'Function Graph');

    hold(ax, 'off');

end