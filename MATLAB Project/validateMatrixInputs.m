function [valid, msg] = validateMatrixInputs(app)
% VALIDATEMATRIXINPUTS  Validates matrix inputs before computing.

    valid = false;
    msg   = '';
    op    = app.MethodDropDown_Matrix.Value;

    % Read Matrix A directly from table
    rawA = app.MatrixATable.Data;
    if isempty(rawA)
        msg = 'Matrix A is empty. Press Generate Matrix first.';
        return;
    end
    if iscell(rawA), A = cell2mat(rawA); else, A = double(rawA); end
    if any(isnan(A(:)))
        msg = 'Matrix A contains empty cells. Fill all values before solving.';
        return;
    end

    % Square matrix check for single-matrix operations
    squareOps = {'Determinant','Inverse','Matrix Power','Adjoint Matrix'};
    if ismember(op, squareOps) && size(A,1) ~= size(A,2)
        msg = sprintf('%s requires a square matrix. Current: %dx%d.', ...
            op, size(A,1), size(A,2));
        return;
    end

    % Two-matrix operations — validate Matrix B
    binaryOps = {'Matrix Addition','Matrix Multiplication','Solve Linear System'};
    if ismember(op, binaryOps)
        rawB = app.MatrixBTable.Data;
        if isempty(rawB)
            msg = 'Matrix B is empty. Press Generate Matrix first.';
            return;
        end
        if iscell(rawB), B = cell2mat(rawB); else, B = double(rawB); end
        if any(isnan(B(:)))
            msg = 'Matrix B contains empty cells.';
            return;
        end

        switch op
            case 'Matrix Addition'
                if ~isequal(size(A), size(B))
                    msg = sprintf('Addition requires same size. A=%dx%d, B=%dx%d.', ...
                        size(A,1),size(A,2),size(B,1),size(B,2));
                    return;
                end
            case 'Matrix Multiplication'
                if size(A,2) ~= size(B,1)
                    msg = sprintf('Multiplication: cols(A)=%d must equal rows(B)=%d.', ...
                        size(A,2), size(B,1));
                    return;
                end
            case 'Solve Linear System'
                if size(A,1) ~= size(B,1)
                    msg = sprintf('Solve: rows(A)=%d must equal rows(b)=%d.', ...
                        size(A,1), size(B,1));
                    return;
                end
        end
    end

    % Power must be integer
    if strcmp(op, 'Matrix Power')
        n = app.PowerEditField.Value;
        if n ~= floor(n)
            msg = 'Power (n) must be an integer.';
            return;
        end
    end

    valid = true;
end