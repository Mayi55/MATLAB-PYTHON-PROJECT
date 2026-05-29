function result = solveMatrixController(app)
    result.success = false;
    result.matrix  = [];
    result.scalar  = NaN;
    result.label   = '';
    result.message = '';

    try
        [valid, msg] = validateMatrixInputs(app);
        if ~valid
            result.message = msg;
            return;
        end

        rawA = app.MatrixATable.Data;
        if isempty(rawA)
            result.message = 'Matrix A is empty. Press Generate Matrix first.';
            return;
        end
        if iscell(rawA), A = cell2mat(rawA); else, A = double(rawA); end

        op = strtrim(app.MethodDropDown_Matrix.Value);

        % ── Equation parsing — only for Solve Linear System ─────────
        if strcmp(op, 'Solve Linear System')
            eqnStr = strtrim(app.EquationTextField.Value);
            if ~isempty(eqnStr) && ~strcmp(eqnStr, 'A*X=B')
                parsed = parseMatrixEquation(eqnStr);
                if ~isempty(parsed)
                    op = parsed;
                else
                    result.message = sprintf(['Unrecognised equation: "%s"\n' ...
                        'Supported: A*X=B | A+B | A-B | A*B | det(A) | inv(A) | A^T | A^n'], eqnStr);
                    return;
                end
            end
        end

        % ── Load Matrix B if needed ──────────────────────────────────
        binaryOps = {'Matrix Addition','Matrix Multiplication','Solve Linear System','Matrix Subtraction'};
        if ismember(op, binaryOps)
            rawB = app.MatrixBTable.Data;
            if isempty(rawB)
                result.message = 'Matrix B is empty. Press Generate Matrix first.';
                return;
            end
            if iscell(rawB), B = cell2mat(rawB); else, B = double(rawB); end
        end

        switch op
            case 'Matrix Addition'
                if ~isequal(size(A), size(B))
                    result.message = sprintf('Size mismatch: A=%dx%d, B=%dx%d.', size(A,1),size(A,2),size(B,1),size(B,2));
                    return;
                end
                result.matrix = A + B;
                result.label  = sprintf('Result: [A] + [B]   |   Formula: Cij = Aij + Bij   |   Size: %dx%d', size(result.matrix,1),size(result.matrix,2));

            case 'Matrix Subtraction'
                if ~isequal(size(A), size(B))
                    result.message = sprintf('Size mismatch: A=%dx%d, B=%dx%d.', size(A,1),size(A,2),size(B,1),size(B,2));
                    return;
                end
                result.matrix = A - B;
                result.label  = sprintf('Result: [A] - [B]   |   Formula: Cij = Aij - Bij   |   Size: %dx%d', size(result.matrix,1),size(result.matrix,2));

            case 'Matrix Multiplication'
                if size(A,2) ~= size(B,1)
                    result.message = sprintf('Multiplication: cols(A)=%d must equal rows(B)=%d.', size(A,2),size(B,1));
                    return;
                end
                result.matrix = A * B;
                result.label  = sprintf('Result: [A] x [B]   |   Formula: Cij = Sum(Aik*Bkj)   |   Size: %dx%d', size(result.matrix,1),size(result.matrix,2));

            case 'Determinant'
                if size(A,1) ~= size(A,2)
                    result.message = 'Determinant requires a square matrix.';
                    return;
                end
                d = det(A);
                result.scalar = d;
                result.matrix = d;
                result.label  = sprintf('Result: det(A) = %.6f   |   Method: Cofactor Expansion', d);

            case 'Inverse'
                if size(A,1) ~= size(A,2)
                    result.message = 'Inverse requires a square matrix.';
                    return;
                end
                d = det(A);
                if abs(d) < 1e-10
                    result.message = sprintf('Singular matrix (det=%.2e). Inverse does not exist.', d);
                    return;
                end
                result.matrix = A \ eye(size(A));
                result.label  = sprintf('Result: A^-1   |   Method: Gauss-Jordan   |   det(A) = %.6f', d);

            case 'Transpose'
                result.matrix = A';
                result.label  = sprintf('Result: A^T   |   Formula: rows become columns   |   Size: %dx%d', size(result.matrix,1),size(result.matrix,2));

            case 'Matrix Power'
                if size(A,1) ~= size(A,2)
                    result.message = 'Matrix Power requires a square matrix.';
                    return;
                end
                n = app.PowerEditField.Value;
                if n ~= floor(n)
                    result.message = 'Power (n) must be an integer.';
                    return;
                end
                result.matrix = A ^ n;
                result.label  = sprintf('Result: A^%d   |   Formula: repeated multiplication', n);

            case 'Solve Linear System'
                if size(A,1) ~= size(A,2)
                    result.message = 'Coefficient matrix A must be square for Ax = b.';
                    return;
                end
                if size(A,1) ~= size(B,1)
                    result.message = sprintf('rows(A)=%d must equal rows(b)=%d.', size(A,1),size(B,1));
                    return;
                end
                if abs(det(A)) < 1e-10
                    result.message = 'Singular system — no unique solution exists.';
                    return;
                end
                result.matrix = A \ B;
                result.label  = 'Result: Solution vector x   |   Method: Gaussian Elimination   |   Ax = b';

            case 'Adjoint Matrix'
                if size(A,1) ~= size(A,2)
                    result.message = 'Adjoint requires a square matrix.';
                    return;
                end
                d = det(A);
                if abs(d) < 1e-10
                    result.message = 'Singular matrix. Adjoint is undefined.';
                    return;
                end
                result.matrix = round(d * (A \ eye(size(A))), 10);
                result.label  = 'Result: adj(A) = (cofactor(A))^T';

            otherwise
                result.message = sprintf('Operation not implemented: %s', op);
                return;
        end

        if isnumeric(result.matrix) && ~isscalar(result.matrix)
            rounded = round(result.matrix);
            if max(abs(result.matrix(:) - rounded(:))) < 1e-9
                result.matrix = rounded;
            end
        end

        result.success = true;
        result.message = [op, ' computed successfully.'];

    catch ME
        result.message = ME.message;
    end
end