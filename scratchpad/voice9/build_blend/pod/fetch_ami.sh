# fetch the one AMI ihm parquet that holds FEE060 (CC BY 4.0) into its own new empty dir; verify the LFS sha256
set -e
D=/workspace/taylor/voice9/build_blend/dl_ami
mkdir -p $D
cd $D
curl -sSL --retry 3 -o train-00017-of-00042.parquet https://huggingface.co/datasets/edinburghcstr/ami/resolve/main/ihm/train-00017-of-00042.parquet
sha256sum train-00017-of-00042.parquet > train-00017-of-00042.parquet.sha256
cat train-00017-of-00042.parquet.sha256
echo FETCH-DONE
