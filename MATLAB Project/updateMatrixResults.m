function updateMatrixResults(app, result)
% UPDATEMATRIXRESULTS  Displays matrix result. Always clears previous result first.

    % Always clear previous result before showing new one
    app.MatrixResultLabel.Text       = '';
    app.MatrixResultTable.Data       = {};
    app.MatrixResultTable.ColumnName = {};

    if ~result.success
        app.ErrorLabel.Text  = ['Error: ', result.message];
        app.ResultLabel.Text = 'Result:';
        app.StatusLabel.Text = 'Status: Failed';
        return;
    end

    app.ErrorLabel.Text           = '';
    app.StatusLabel.Text          = 'Status: Success';
    app.ResultLabel.Text          = 'Result: Computed';
    app.MatrixResultPanel.Visible = 'on';
    app.MatrixResultLabel.Text    = result.label;

    mat = result.matrix;

    if isempty(mat)
        return;
    end

    % Scalar (e.g. determinant)
    if isscalar(mat)
        app.MatrixResultTable.ColumnName = {'Value'};
        app.MatrixResultTable.Data       = {mat};
        return;
    end

    % Matrix result
    if isvector(mat)
        mat = mat(:);
    end

    n = size(mat, 2);
    app.MatrixResultTable.ColumnName = compose('Col %d', 1:n);
    app.MatrixResultTable.Data       = num2cell(mat);
end