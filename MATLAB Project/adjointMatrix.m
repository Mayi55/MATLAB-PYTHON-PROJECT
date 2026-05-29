% =========================
% matrix/adjointMatrix.m
% =========================

function [result,summary] = adjointMatrix(A)

[r,c] = size(A);

if r ~= c
    error('Matrix must be square');
end

n = r;

cofactorMatrix = zeros(n);

for i = 1:n

    for j = 1:n

        minor = A;

        minor(i,:) = [];
        minor(:,j) = [];

        cofactorMatrix(i,j) = ...
            ((-1)^(i+j)) * det(minor);

    end

end

result = cofactorMatrix';

summary = ...
    'Adjoint matrix solved using cofactor transpose method';

end

