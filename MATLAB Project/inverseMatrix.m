% =========================
% matrix/inverseMatrix.m
% =========================

function [result,summary] = inverseMatrix(A)

[r,c] = size(A);

if r ~= c
    error('Matrix must be square');
end

if det(A) == 0
    error('Singular matrix detected');
end

n = size(A,1);

I = eye(n);

augmented = [A I];

for i = 1:n

    pivot = augmented(i,i);

    if pivot == 0
        error('Zero pivot encountered');
    end

    augmented(i,:) = augmented(i,:) / pivot;

    for j = 1:n

        if i ~= j

            factor = augmented(j,i);

            augmented(j,:) = ...
                augmented(j,:) - ...
                factor * augmented(i,:);

        end

    end

end

result = augmented(:,n+1:end);

summary = ...
    'Inverse solved using Gauss-Jordan elimination';

end

