function createMatrixTables(app, rows, cols)
app.MatrixATable.Data = zeros(rows, cols);
app.MatrixATable.ColumnName = compose("Col %d", 1:cols);
app.MatrixATable.ColumnEditable = true(1, cols);

app.MatrixBTable.Data = zeros(rows, cols);
app.MatrixBTable.ColumnName = compose("Col %d", 1:cols);
app.MatrixBTable.ColumnEditable = true(1, cols);

% Adjust layout dynamically for Matrix C if needed
if isprop(app, 'MatrixCTable') && ~isempty(app.MatrixCTable) && ishandle(app.MatrixCTable)
    app.MatrixCTable.Data = zeros(rows, cols);
    app.MatrixCTable.ColumnName = compose("Col %d", 1:cols);
    app.MatrixCTable.ColumnEditable = true(1, cols);
end
end