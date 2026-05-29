function updateRootResults(app, result)
% UPDATEROOTRESULTS  Updates right-panel after root solve.

    if ~result.success
        app.ErrorLabel.Text  = ['Error: ', result.message];
        app.ResultLabel.Text = 'Result:';
        app.StatusLabel.Text = 'Status: Failed';
        return;
    end

    % Build root string
    numRoots = numel(result.roots);
    if numRoots == 1
        rootStr = sprintf('Root = %.6f', result.roots(1));
    else
        parts   = arrayfun(@(r) sprintf('%.6f', r), result.roots, 'UniformOutput', false);
        rootStr = ['Roots = [', strjoin(parts, ',  '), ']'];
    end

    app.ResultLabel.Text = ['Result:  ', rootStr];
    app.StatusLabel.Text = result.message;
    app.ErrorLabel.Text  = '';

    % Apply correct column headers
    if ~isempty(result.colNames)
        app.UITable.ColumnName = result.colNames;
    end

    % Show FIRST root's iterations in table
    if ~isempty(result.iterations) && ~isempty(result.iterations{1})
        app.UITable.Data = result.iterations{1};
    end

    app.UITable.ColumnWidth = 'auto';

    % Plot ALL roots
    updateGraph(app, result);
end