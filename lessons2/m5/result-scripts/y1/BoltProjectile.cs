using UnityEngine;

namespace Lessons.M5.Y1
{
    public class BoltProjectile : MonoBehaviour
    {
        public float speed = 10f;
        public float lifeTime = 2f;

        // Вызывается один раз при появлении стрелы
        void Start()
        {
            // Стрела сама убирает себя через lifeTime секунд
            Destroy(gameObject, lifeTime);
        }

        // Вызывается каждый кадр
        void Update()
        {
            // Летим вперёд — туда, куда смотрит нос стрелы
            transform.position += transform.up * speed * Time.deltaTime;
        }
    }
}
